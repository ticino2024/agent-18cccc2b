from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(gt=0)


class ProductCreate(ProductBase):
    quantity: int = Field(default=0, ge=0)
    threshold: int = Field(default=5, ge=0)


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, gt=0)
    quantity: Optional[int] = Field(default=None, ge=0)
    threshold: Optional[int] = Field(default=None, ge=0)


class InventoryRead(BaseModel):
    quantity: int
    threshold: int

    class Config:
        from_attributes = True


class ProductRead(ProductBase):
    id: int
    inventory: InventoryRead | None
    created_at: datetime

    class Config:
        from_attributes = True

