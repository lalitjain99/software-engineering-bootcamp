from sqlalchemy.orm import Session

from app.exceptions.products import ProductNotFoundError
from app.repositories import product_repository
from app.schemas.products import ProductResponse


def get_products(session: Session) -> list[ProductResponse]:

    products = product_repository.get_all_products(session=session)
    products_list = []
    for product in products:
        response = ProductResponse.model_validate(product, from_attributes=True)
        products_list.append(response)

    return products_list


def get_product_by_id(session: Session, product_id: int) -> ProductResponse:
    product = product_repository.get_product_by_id(
        session=session, product_id=product_id
    )
    if product is None:
        raise ProductNotFoundError(product_id=product_id)
    return ProductResponse.model_validate(product, from_attributes=True)
