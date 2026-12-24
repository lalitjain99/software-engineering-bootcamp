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
        pytest.param(-100, "greater_than", id="negative-price"),
        pytest.param(0, "greater_than", id="zero-price"),
        pytest.param("100", "int_type", id="string-price"),
        pytest.param(100.50, "int_type", id="float-price"),
        pytest.param(True, "int_type", id="boolean-price"),
        pytest.param(None, "int_type", id="null-price" ),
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


def test_product_create_accepts_minimum_valid_price():
    payload = {
            "name": "Laptop",
            "sku" : "LAP-001",
            "price_minor": 1,
        }

    product = ProductCreate(**payload)

    assert product.price_minor == 1

@pytest.mark.parametrize(
        "field_name, invalid_value, expected_error_type",
        [
            pytest.param("name", "", "string_too_short", id="name-empty-string"),
            pytest.param("name", " ", "string_too_short", id="name-whitespace-string"),
            pytest.param("name", None, "string_type", id="name-No-string"),
            pytest.param("sku", "", "string_too_short", id="sku-empty-string"),
            pytest.param("sku", " ", "string_too_short", id="sku-whitespace-string"),
            pytest.param("sku", None, "string_type", id="sku-No-string"),
            
        ]
)
def test_product_create_rejects_invalid_string_fields(field_name,invalid_value,expected_error_type):
    payload = {
                "name": "Laptop",
                "sku" : "LAP-001",
                "price_minor": 45000,
            }

    payload[field_name] = invalid_value

    with pytest.raises(ValidationError) as exc_info:
            ProductCreate(**payload)
    
    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == (field_name,)
    assert errors[0]["type"] == expected_error_type

    
    