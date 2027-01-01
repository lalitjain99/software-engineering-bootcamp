from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.products import ProductResponse
from app.services import products as srvc_product

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
def get_all_products(db_session: Annotated[Session, Depends(get_db)]):
    products = srvc_product.get_products(session=db_session)

    return products


@router.get("/{product_id}", response_model=ProductResponse)
def get_product_by_id(
    product_id: Annotated[
        int,
        Path(
            gt=0,
            title="Product ID",
            description="The unique positive integer ID of the product",
        ),
    ],
    db_session: Annotated[Session, Depends(get_db)],
):
    product = srvc_product.get_product_by_id(session=db_session, product_id=product_id)
    return product
