from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WarehouseCreate(BaseModel):
    name: str
    address: Optional[str] = None


class WarehouseOut(BaseModel):
    id: int
    name: str
    address: Optional[str]

    class Config:
        from_attributes = True