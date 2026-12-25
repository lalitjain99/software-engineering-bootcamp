from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: int = Field(gt=0, strict=True)
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value: str) -> str:
        return value.upper()


class ProductResponse(BaseModel):
    id: int
    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    price_minor: int = Field(gt=0, strict=True)
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
