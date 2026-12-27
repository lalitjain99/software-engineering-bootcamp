from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.products import get_products

router = APIRouter()


@router.get("/products")
def get_all_products(db_session: Annotated[Session, Depends(get_db)]):
    get_products(session=db_session)
