from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product


def get_all_products(session: Session) -> list[Product]:
    statement = select(Product).order_by(Product.id)

    return list(session.scalars(statement))


def get_product_by_id(session: Session, product_id: int) -> Product | None:
    product = session.get(id, product_id)

    if not product:
        return None

    return product
