import pytest

from app.schemas.products import ProductCreate


def test_product_create_accepts_valid_input():
    product = ProductCreate(name = "Laptop",
                        sku = "Electronics",
                        price_minor = 45000 )

    assert product.name == "Laptop"
    assert product.sku == "Electronics"
    assert product.price_minor == 45000

