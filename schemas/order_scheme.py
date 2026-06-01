from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OrderCreate(BaseModel):
    product_uuid: str
    quantity: int
    shipping_address: str


class OrderOut(BaseModel):
    id: int
    buyer_id: int
    product_id: int
    shipping_address: str
    quantity: int
    total_price: float
    status: str
    created_at: datetime
    paid_at: Optional[datetime]
    shipped_at: Optional[datetime]

    class Config:
        from_attributes = True