from pydantic import Field

class ProductCreate:
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: float = Field(gt=0)


class ProductResponse:
    id: int
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: float = Field(gt=0)

