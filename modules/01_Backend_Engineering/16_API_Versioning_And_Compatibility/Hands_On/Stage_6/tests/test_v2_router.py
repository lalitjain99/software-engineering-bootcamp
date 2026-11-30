import pytest
from fastapi.testclient import TestClient
from dependencies import get_product_service
from services.products import ProductNotFoundError
from main import app


class FakeProductService:
    def get_product(self,product_id: int):
        if product_id == 101:
            return {
                "id": 101,
                "name": "Shirt",
                "price": 499.96,
                "category": "Clothing",
                "stock": 4,
                "discount_percentage": 0
            }
        
        raise ProductNotFoundError(product_id=product_id)

@pytest.fixture
def client():

    app.dependency_overrides[get_product_service] = ( 
        lambda: FakeProductService() 
        )
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_product_service,None)


def test_get_products_v2_success(client):
    response = client.get("/api/v2/products/101")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 101
    assert data["name"] == "Shirt"
    assert data["price"] == 499.96
    assert data["category"] == "Clothing"
    assert data["stock"] == 4
    assert data["discount_percentage"] == 0

def test_get_products_v2_missing_product(client):
    response = client.get("/api/v2/products/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Product with product id 999 not found"