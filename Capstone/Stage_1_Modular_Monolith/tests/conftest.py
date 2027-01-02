import pytest
from fastapi.testclient import TestClient

from app.models.product import Product
from app.services import products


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


@pytest.fixture
def mock_get_product_by_id(sample_products, monkeypatch):
    def fake_get_product_by_id(session, product_id):
        return next(
            (product for product in sample_products if product.id == product_id),
            None,
        )

    monkeypatch.setattr(
        products.product_repository, "get_product_by_id", fake_get_product_by_id
    )
