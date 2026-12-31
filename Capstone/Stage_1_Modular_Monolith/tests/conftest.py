import pytest
from fastapi.testclient import TestClient

from app.models.product import Product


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


@pytest.fixture
def sample_products() -> list[Product]:
    return [
        Product(id=1, name="Laptop", sku="LAP-001", price_minor=4500000),
        Product(id=2, name="Keyboard", sku="KEY-001", price_minor=150000),
    ]
