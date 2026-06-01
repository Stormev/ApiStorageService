from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PaymentConfirm(BaseModel):
    order_id: int
    external_txn_id: Optional[str] = None


class PaymentOut(BaseModel):
    id: int
    order_id: int
    amount: float
    payment_status: str
    external_txn_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True