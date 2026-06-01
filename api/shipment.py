from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import Order, Product, StockMovement, Shipment, Payment, Warehouse
from .auth import get_current_user
from utils.check_payment import check_payment

router = APIRouter(prefix="/shipment", tags=["Shipment"])


@router.post("/process/{order_id}")
def process_shipment(
    order_id: int,
    warehouse_id: int = Query(None, description="ID склада для списания товара. Если не указан, используется первый доступный склад."),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status in ["shipped", "delivered", "cancelled"]:
        raise HTTPException(status_code=400, detail=f"Order already {order.status}")

    payment_record_id = None

    # Проверка оплаты
    if order.status == "pending":
        paid, external_id = check_payment(order.id, order.total_price, db=db)
        if not paid:
            raise HTTPException(status_code=402, detail="Payment not confirmed")

        existing = db.query(Payment).filter(
            Payment.order_id == order.id,
            Payment.payment_status == "success"
        ).first()
        if not existing:
            payment_record = Payment(
                order_id=order.id,
                amount=order.total_price,
                payment_status="success",
                external_txn_id=external_id
            )
            db.add(payment_record)
            db.flush()
            payment_record_id = payment_record.id
        else:
            payment_record_id = existing.id

        order.status = "paid"
        order.paid_at = datetime.now()
        db.commit()

    if order.status != "paid":
        raise HTTPException(status_code=400, detail=f"Cannot ship order with status {order.status}")

    # Списание товара
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if not product or product.quantity_available < order.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock")

    if warehouse_id is None:
        first_warehouse = db.query(Warehouse).first()
        if not first_warehouse:
            raise HTTPException(status_code=500, detail="No warehouses configured. Please add a warehouse.")
        warehouse_id = first_warehouse.id

    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail=f"Warehouse with id {warehouse_id} not found")

    product.quantity_available -= order.quantity
    movement = StockMovement(
        product_id=product.id,
        warehouse_id=warehouse_id,
        quantity_change=-order.quantity,
        movement_type="shipment",
        reference_id=order.id
    )
    db.add(movement)

    shipment = Shipment(order_id=order.id, shipped_at=datetime.now())
    db.add(shipment)

    order.status = "shipped"
    order.shipped_at = datetime.now()
    db.commit()

    return {
        "message": f"Order {order_id} shipped",
        "payment_record_id": payment_record_id
    }