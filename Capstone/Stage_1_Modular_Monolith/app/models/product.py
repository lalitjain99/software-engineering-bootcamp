from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Identity,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint(
            "price_minor > 0",
            name="ck_products_price_minor_positive",
        ),
        CheckConstraint(
            "btrim(name) <> ''",
            name="ck_products_name_not_blank",
        ),
        CheckConstraint(
            "sku <> '' AND sku = upper(btrim(sku))",
            name="ck_products_sku_format",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        Text,
    )

    sku: Mapped[str] = mapped_column(
        Text,
        unique=True,
    )

    price_minor: Mapped[int] = mapped_column(
        BigInteger,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.statement_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.statement_timestamp(),
    )
