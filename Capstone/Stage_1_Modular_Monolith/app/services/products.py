from sqlalchemy.orm import Session

from app.repositories.product_repository import get_all_products
from app.schemas.products import ProductResponse


def get_products(session: Session) -> list:
    products = get_all_products(session=session)
    response = ProductResponse.model_validate(products[0], from_attributes=True)
    print(type(response))
    print(response.model_dump())
