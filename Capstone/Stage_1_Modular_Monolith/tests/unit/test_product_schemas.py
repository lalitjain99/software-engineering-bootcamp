import pytest
from pydantic import ValidationError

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


def test_product_create_rejects_negative_price():
    payload = {
        "name": "Laptop",
        "sku" : "LAP-001",
        "price_minor":	-100,
    }

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == ("price_minor",)
    assert errors[0]["type"] == "greater_than"
    assert errors[0]["ctx"]["gt"] == 0

