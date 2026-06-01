from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StockMovementCreate(BaseModel):
    product_id: int
    warehouse_id: int
    quantity_change: int      # положительное = приход а отрицательное = отгрузка
    movement_type: str        # arrival или shipment
    reference_id: Optional[int] = None   # order_id или поставка


class StockMovementOut(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    quantity_change: int
    movement_type: str
    reference_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True