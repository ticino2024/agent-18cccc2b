from typing import List

from pydantic import BaseModel, Field


class CartItemRequest(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int

    class Config:
        from_attributes = True


class CartRead(BaseModel):
    items: List[CartItemRead]
    total: float

