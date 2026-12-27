from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.products import ProductResponse
from app.services.products import get_products

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
def get_all_products(db_session: Annotated[Session, Depends(get_db)]):
    products = get_products(session=db_session)

    return products
