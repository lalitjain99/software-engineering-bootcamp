from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from main import app
from security import JWT_SECRET


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_auth_login_valid_credentials(client):
    response = client.post(
        "/auth/login",
        params={"user": "lalit", "password": "abc"},
    )

    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_auth_login_invalid_credentials(client):
    response = client.post(
        "/auth/login",
        params={"user": "lalit", "password": "adddbc"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}


def test_auth_profile(client):
    login_response = client.post(
        "/auth/login",
        params={"user": "lalit", "password": "abc"},
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]
    profile_response = client.get(
        "/profile",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert profile_response.status_code == 200

    profile_data = profile_response.json()
    assert profile_data["sub"] == "lalit"
    assert profile_data["role"] == "admin"


def test_auth_admin_positive_authorization(client):
    login_response = client.post(
        "/auth/login",
        params={"user": "lalit", "password": "abc"},
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]
    admin_response = client.get(
        "/admin",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert admin_response.status_code == 200
    assert admin_response.json() == {"user": "you are an admin user"}


def test_auth_admin_negative_authorization(client):
    login_response = client.post(
        "/auth/login",
        params={"user": "Sheffy", "password": "abcd"},
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]
    admin_response = client.get(
        "/admin",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert admin_response.status_code == 403
    assert admin_response.json()["detail"] == (
        "authentication succeeded, but permission is insufficient"
    )


def test_auth_profile_without_authorization_header(client):
    profile_response = client.get(
        "/profile",
    )

    assert profile_response.status_code == 401
    profile_data = profile_response.json()
    assert profile_data["detail"] == "Missing Bearer token"


def test_auth_profile_malformed_token(client):
    profile_response = client.get(
        "/profile",
        headers={"Authorization": "Bearer aabsbdbsdadk"},
    )

    assert profile_response.status_code == 401
    profile_data = profile_response.json()
    assert profile_data["detail"] == "Invalid or expired access token"


def test_auth_profile_expired_token(client):
    expired_token = jwt.encode(
        {
            "sub": "lalit",
            "role": "admin",
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
        },
        JWT_SECRET,
        algorithm="HS256",
    )

    profile_response = client.get(
        "/profile",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert profile_response.status_code == 401
    assert profile_response.json()["detail"] == "Invalid or expired access token"
