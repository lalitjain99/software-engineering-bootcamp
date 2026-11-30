import pytest
from pydantic import ValidationError

from repositories.products import ProductRepository
from schemas.v2.products import ProductResponse


@pytest.fixture
def product_repository():
    product_repo = ProductRepository()
    yield product_repo


def test_product_response_after_backfill(product_repository):
    product_repository.backfill_missing_discounts()
    product_101 = product_repository.get_product(101)
    response_101 = ProductResponse(**product_101)
    assert response_101.discount_percentage == 0

    product_102 = product_repository.get_product(102)
    response_102 = ProductResponse(**product_102)
    assert response_102.discount_percentage == 20

    product_103 = product_repository.get_product(103)
    response_103 = ProductResponse(**product_103)
    assert response_103.discount_percentage == 0


def test_missing_data_before_backfill(product_repository):
    product_101 = product_repository.get_product(101)
    with pytest.raises(ValidationError):
        ProductResponse(**product_101)

