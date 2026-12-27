from sqlalchemy.orm import Session

from app.repositories.product_repository import get_all_products
from app.schemas.products import ProductResponse


def get_products(session: Session) -> list[ProductResponse]:

    products = get_all_products(session=session)
    products_list = []
    for product in products:
        response = ProductResponse.model_validate(product, from_attributes=True)
        products_list.append(response)

    return products_list
