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

@pytest.mark.parametrize(
    "invalid_price, expected_error_type",
    [
       (-100,"greater_than"),
       (0,"greater_than"),
       (100.50,"int_type"),
       ("100","int_type"),
       (True,"int_type"),
       (None,"int_type"),
    ],
)
def test_product_create_rejects_invalid_price(invalid_price, expected_error_type):
    payload = {
        "name": "Laptop",
        "sku" : "LAP-001",
        "price_minor": invalid_price,
    }

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == ("price_minor",)
    assert errors[0]["type"] == expected_error_type

