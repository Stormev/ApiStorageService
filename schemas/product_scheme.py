from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProductCreate(BaseModel):
    uuid: str
    name: str
    description: Optional[str] = None
    price: float
    quantity_available: int


class ProductOut(BaseModel):
    id: int
    uuid: str
    name: str
    description: Optional[str]
    price: float
    quantity_available: int
    seller_id: int
    created_at: datetime

    class Config:
        from_attributes = True