import pytest

from app.schemas.products import ProductCreate


def test_product_create_accepts_valid_input():
    payload = {
        "name": "Laptop",
        "sku": "LAP-001",
        "price_minor": 45000,
    }
    product = ProductCreate(**payload)

    assert product.name == "Laptop"
    assert product.sku == "LAP-001"
    assert product.price_minor == 45000
    assert type(product.price_minor) is int

