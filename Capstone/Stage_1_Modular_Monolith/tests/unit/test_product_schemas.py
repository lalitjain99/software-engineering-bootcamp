import pytest
from pydantic import ValidationError

from app.schemas.products import ProductCreate, ProductResponse


@pytest.fixture
def valid_product_payload():
    return {
        "name": "Laptop",
        "sku": "LAP-001",
        "price_minor": 45000,
    }


def test_product_create_accepts_valid_input(valid_product_payload):

    product = ProductCreate(**valid_product_payload)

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
        pytest.param(None, "int_type", id="null-price"),
    ],
)
def test_product_create_rejects_invalid_price(
    valid_product_payload, invalid_price, expected_error_type
):

    valid_product_payload["price_minor"] = invalid_price

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**valid_product_payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == ("price_minor",)
    assert errors[0]["type"] == expected_error_type


def test_product_create_accepts_minimum_valid_price(valid_product_payload):
    valid_product_payload["price_minor"] = 1

    product = ProductCreate(**valid_product_payload)

    assert product.price_minor == 1


@pytest.mark.parametrize(
    "field_name, invalid_value, expected_error_type",
    [
        pytest.param("name", "", "string_too_short", id="empty-name"),
        pytest.param("name", " ", "string_too_short", id="whitespace-name"),
        pytest.param("name", None, "string_type", id="null-name"),
        pytest.param("sku", "", "string_too_short", id="empty-sku"),
        pytest.param("sku", " ", "string_too_short", id="whitespace-sku"),
        pytest.param("sku", None, "string_type", id="null-sku"),
    ],
)
def test_product_create_rejects_invalid_string_fields(
    valid_product_payload, field_name, invalid_value, expected_error_type
):

    valid_product_payload[field_name] = invalid_value

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**valid_product_payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == (field_name,)
    assert errors[0]["type"] == expected_error_type


@pytest.mark.parametrize(
    "field_name, value, expected_value",
    [
        pytest.param("name", "  Laptop  ", "Laptop", id="name-whitespace"),
        pytest.param("sku", "  LAP-001  ", "LAP-001", id="sku-whitespace"),
    ],
)
def test_product_create_strips_surrounding_whitespace(
    valid_product_payload, field_name, value, expected_value
):

    valid_product_payload[field_name] = value

    product = ProductCreate(**valid_product_payload)

    assert getattr(product, field_name) == expected_value


@pytest.mark.parametrize(
    "field_name, expected_error_type",
    [
        pytest.param("name", "missing", id="missing-name"),
        pytest.param("sku", "missing", id="missing-sku"),
        pytest.param("price_minor", "missing", id="missing-price"),
    ],
)
def test_product_create_rejects_missing_required_fields(
    valid_product_payload, field_name, expected_error_type
):
    valid_product_payload.pop(field_name)

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**valid_product_payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == (field_name,)
    assert errors[0]["type"] == expected_error_type


def test_product_create_rejects_client_supplied_id(valid_product_payload):
    valid_product_payload["id"] = 101

    with pytest.raises(ValidationError) as exc_info:
        ProductCreate(**valid_product_payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == ("id",)
    assert errors[0]["type"] == "extra_forbidden"


def test_product_response_accepts_valid_input(valid_product_payload):
    expected_response = {
        "id": 101,
        **valid_product_payload,
    }

    product = ProductResponse(id=101, **valid_product_payload)

    actual_response = product.model_dump()

    assert actual_response == expected_response
    assert type(actual_response["id"]) is int
    assert type(actual_response["price_minor"]) is int


def test_product_response_rejects_missing_id(valid_product_payload):

    with pytest.raises(ValidationError) as exc_info:
        ProductResponse(**valid_product_payload)

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["loc"] == ("id",)
    assert errors[0]["type"] == "missing"

@pytest.mark.parametrize(
        "sku_input, exp_output",
        [
            pytest.param("lap-001",	"LAP-001", id="sku-norm-test1"),
            pytest.param("Lap-001", "LAP-001", id="sku-norm-test2"),
            pytest.param(" lap-001 ", "LAP-001", id="sku-norm-test3"),
            pytest.param("LAP-001", "LAP-001", id="sku-norm-test4"),
        ]
)
def test_product_create_normalizes_sku(valid_product_payload,sku_input, exp_output):
    valid_product_payload["sku"] = sku_input
    product = ProductCreate(**valid_product_payload)

    assert product.sku == exp_output


def test_product_create_preserves_name_case(valid_product_payload):
    valid_product_payload["name"] = "Macbook Pro"
    product = ProductCreate(**valid_product_payload)

    assert product.name == "Macbook Pro"