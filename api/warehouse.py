from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import User, Product, Order, StockMovement, Shipment, Payment, Warehouse
from .auth import get_current_employee
from sqlalchemy import func

router = APIRouter(prefix="/warehouse", tags=["Warehouse"])


# подтверждение прибытия товара
@router.post("/arrival")
def confirm_arrival(
    product_id: int,
    quantity: int,
    warehouse_id: int,
    employee: User = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.quantity_available += quantity

    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not exist")

    movement = StockMovement(
        product_id=product_id,
        warehouse_id=warehouse_id,
        quantity_change=quantity,
        movement_type="arrival"
    )
    db.add(movement)
    db.commit()

    return {"message": f"Added {quantity} units to product {product_id}"}


@router.post("/confirm/{order_id}")
def confirm_delivery(
        order_id: int,
        employee: User = Depends(get_current_employee),
        db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status != "shipped":
        raise HTTPException(status_code=400, detail=f"Cannot deliver order with status {order.status}")

    shipment = db.query(Shipment).filter(Shipment.order_id == order_id).first()
    if not shipment:
        shipment = Shipment(order_id=order_id, delivered_at=datetime.now())
        db.add(shipment)
    else:
        shipment.delivered_at = datetime.now()

    # 4. Обновляем статус заказа
    order.status = "delivered"

    db.commit()

    return {"message": f"order {order_id} marked as delivered"}


@router.get("/products/{warehouse_id}")
def get_warehouse_products(
    warehouse_id: int,
    employee: User = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not found")

    results = db.query(
        StockMovement.product_id,
        func.sum(StockMovement.quantity_change).label("quantity_on_warehouse")
    ).filter(StockMovement.warehouse_id == warehouse_id).group_by(StockMovement.product_id).all()

    product_ids = [r.product_id for r in results]
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    product_map = {p.id: p for p in products}

    response = []
    for r in results:
        product = product_map.get(r.product_id)
        if product:
            response.append({
                "product_id": product.id,
                "uuid": product.uuid,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "quantity_on_warehouse": r.quantity_on_warehouse
            })
    return response