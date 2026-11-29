import pytest
from repositories.products import ProductRepository

@pytest.fixture
def create_product_service():
    product_repo = ProductRepository()
    yield product_repo


def test_product_before_backfill(create_product_service):
    product_101 = create_product_service.get_product(101)
    assert product_101 == {
            "id": 101,
            "name": "Monitor",
            "price": 999.99,
            "category": "Electronics",
            "stock": 3,
        }

    product_102 = create_product_service.get_product(102)
    assert product_102 == {
            "id": 102,
            "name": "Keyboard",
            "price": 99.99,
            "category": "Electronics",
            "stock": 6,
            "discount_percentage": 20
        }

    product_103 = create_product_service.get_product(103)
    assert product_103 == {
            "id": 103,
            "name": "Mouse",
            "price": 9.99,
            "category": "Electronics",
            "stock": 6
        }


def test_product_after_backfill(create_product_service):
    create_product_service.backfill_missing_discounts()
    product_101 = create_product_service.get_product(101)
    assert product_101 == {
            "id": 101,
            "name": "Monitor",
            "price": 999.99,
            "category": "Electronics",
            "stock": 3,
            "discount_percentage": 0
        }
    
    product_102 = create_product_service.get_product(102)
    assert product_102 == {
            "id": 102,
            "name": "Keyboard",
            "price": 99.99,
            "category": "Electronics",
            "stock": 6,
            "discount_percentage": 20
        }

    product_103 = create_product_service.get_product(103)
    assert product_103 == {
            "id": 103,
            "name": "Mouse",
            "price": 9.99,
            "category": "Electronics",
            "stock": 6,
            "discount_percentage": 0
        }

    create_product_service.backfill_missing_discounts()

    product_101 = create_product_service.get_product(101)
    assert product_101 == {
            "id": 101,
            "name": "Monitor",
            "price": 999.99,
            "category": "Electronics",
            "stock": 3,
            "discount_percentage": 0
        }
    
    product_102 = create_product_service.get_product(102)
    assert product_102 == {
            "id": 102,
            "name": "Keyboard",
            "price": 99.99,
            "category": "Electronics",
            "stock": 6,
            "discount_percentage": 20
        }
    
    product_103 = create_product_service.get_product(103)
    assert product_103 == {
            "id": 103,
            "name": "Mouse",
            "price": 9.99,
            "category": "Electronics",
            "stock": 6,
            "discount_percentage": 0
        }