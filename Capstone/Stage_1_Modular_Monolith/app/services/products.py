from sqlalchemy.orm import session

from app.schemas.products import ProductResponse


def get_product(session: session) -> ProductResponse:
    pass
