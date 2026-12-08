import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_auth_login_valid_credentials(client):
    response = client.post("/auth/login",params={"user":"lalit", "password":"abc"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_auth_login_invalid_credentials(client):
    response = client.post("/auth/login", params={"user":"lalit", "password":"adddbc"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}

def test_auth_profile(client):
    response = client.post("/auth/login", params={"user":"lalit", "password":"abc"})
    data = response.json()
    access_token = data["access_token"]
    claims = client.get("/profile",headers={"authorization": f"Bearer {access_token}"})
    claims = claims.json()
    assert claims["sub"] == "lalit"
    assert claims["role"] ==  "admin"

def test_auth_admin_authorization(client):
    response = client.post("/auth/login", params={"user":"lalit", "password":"abc"})
    data = response.json()
    access_token = data["access_token"]
    response = client.get("/admin",headers={"authorization": f"Bearer {access_token}"})
    data = response.json()
    assert response.status_code == 200
    assert  data == {"user": "you are an admin user"}
