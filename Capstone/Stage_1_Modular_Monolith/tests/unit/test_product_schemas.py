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
        "price_minor":	-100
    }

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**payload)

    assert exc_info.value.errors() == [
        {
            "type": "greater_than",
            "loc": ("price_minor",),
            "msg": "Input should be greater than 0",
            "input": -100,
            "ctx": {"gt": 0},
            "url": "https://errors.pydantic.dev/2.13/v/greater_than"
        }
    ]


