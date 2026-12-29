import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def test_env(monkeypatch):
    env_vars = {
        "DB_HOST": "localhost",
        "DB_PORT": "5432",
        "DB_NAME": "test_db",
        "DB_USER": "test_user",
        "DB_PASSWORD": "test_pwd",
    }
    for name, value in env_vars.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def client(test_env):
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
