import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def test_env(monkeypatch):
    monkeypatch.setenv(
        "DB_HOST",
        "localhost",
        "DB_PORT",
        "5432",
        "DB_NAME",
        "test_db",
        "DB_USER",
        "test_user",
        "DB_PASSWORD",
        "test_pwd",
    )


@pytest.fixture
def client(test_env):
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
