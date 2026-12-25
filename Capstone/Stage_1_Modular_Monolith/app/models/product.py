from sqlalchemy import BigInteger, Identity, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    sku: Mapped[str] = mapped_column(
        Text,
        unique=True,
    )

    price_minor: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
    )
