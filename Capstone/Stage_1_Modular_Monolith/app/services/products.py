from sqlalchemy.orm import Session

from app.repositories.product_repository import get_all_products
from app.schemas.products import ProductResponse


def get_products(session: Session) -> list[dict]:
    products_list = []
    products = get_all_products(session=session)
    if products:
        for product in products:
            response = ProductResponse.model_validate(
                product, from_attributes=True
            ).model_dump()
            products_list.append(response)

        return products_list
    else:
        return "No product found"
