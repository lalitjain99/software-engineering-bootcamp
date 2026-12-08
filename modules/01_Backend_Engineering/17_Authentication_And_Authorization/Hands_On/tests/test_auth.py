import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_auth_login_valid_credentials(client):
    response = client.post("/auth/login",params = {"user":"lalit", "password":"abc"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_auth_login_invalid_credentials(client):
    response = client.post("/auth/login", params = {"user":"lalit", "password":"adddbc"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}


def test_auth_profile(client):
    response = client.post("/auth/login", params = {"user":"lalit", "password":"abc"})
    assert response.status_code == 200
    data = response.json()
    access_token = data["access_token"]
    profile_response = client.get("/profile",headers = {"authorization": f"Bearer {access_token}"})
    assert profile_response.status_code == 200
    profile_data = profile_response.json()
    assert profile_data["sub"] == "lalit"
    assert profile_data["role"] == "admin"


def test_auth_admin_positive_authorization(client):
    response = client.post("/auth/login", params = {"user":"lalit", "password":"abc"})
    data = response.json()
    access_token = data["access_token"]
    admin_response = client.get("/admin",headers = {"authorization": f"Bearer {access_token}"})
    assert admin_response.status_code == 200

    admin_data = admin_response.json()
    assert  admin_data == {"user": "you are an admin user"}


def test_auth_admin_negative_authorization(client):
    response = client.post("/auth/login", params = {"user":"Sheffy", "password":"abcd"})
    data = response.json()
    access_token = data["access_token"]
    admin_response = client.get("/admin",headers = {"authorization": f"Bearer {access_token}"})
    assert admin_response.status_code == 403

    admin_data = admin_response.json()
    assert admin_data["detail"] == "authentication succeeded, but permission is insufficient"
