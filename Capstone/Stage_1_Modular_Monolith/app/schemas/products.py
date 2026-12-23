from pydantic import BaseModel, Field
from pydantic import ConfigDict



class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: int = Field(gt=0)
    model_config = ConfigDict(str_strip_whitespace=True)


class ProductResponse(BaseModel):
    id: int
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: float = Field(gt=0)
    model_config = ConfigDict(str_strip_whitespace=True)

