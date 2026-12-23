from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: int = Field(gt=0, strict=True)
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ProductResponse(BaseModel):
    id: int
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: int = Field(gt=0, strict=True)
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

