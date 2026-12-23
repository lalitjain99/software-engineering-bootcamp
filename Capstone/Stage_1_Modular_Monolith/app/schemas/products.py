from pydantic import BaseModel, Field

class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: float = Field(gt=0)


class ProductResponse(BaseModel):
    id: int
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: float = Field(gt=0)

