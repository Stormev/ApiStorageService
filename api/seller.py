from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import User, Product, Order, Payment, Shipment
from schemas import PaymentConfirm, ProductCreate, ProductOut
from .auth import get_current_seller

router = APIRouter(prefix="/seller", tags=["Seller"])


# Добавление товара продавцом
@router.post("/products", response_model=ProductOut)
def create_product(
        product: ProductCreate,
        seller: User = Depends(get_current_seller),
        db: Session = Depends(get_db)
):
    db_product = Product(
        uuid=product.uuid,
        name=product.name,
        description=product.description,
        price=product.price,
        quantity_available=product.quantity_available,
        seller_id=seller.id
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


# Получение списка товаров текущего продавца
@router.get("/products/all", response_model=list[ProductOut])
def get_my_products(
    seller: User = Depends(get_current_seller),
    db: Session = Depends(get_db)
):
    products = db.query(Product).filter(Product.seller_id == seller.id).all()
    return products


# Ручное подтверждение оплаты продавцом (альтернативный способ оплаты)
@router.post("/confirm_payment_manual")
def manual_confirm_payment(
        payment: PaymentConfirm,
        seller: User = Depends(get_current_seller),
        db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == payment.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status != "pending":
        raise HTTPException(status_code=400, detail=f"Order already {order.status}")

    product = db.query(Product).filter(Product.id == order.product_id).first()
    if not product or product.seller_id != seller.id:
        raise HTTPException(status_code=403, detail="Access denied: you are not the seller of this product")

    payment_record = Payment(
        order_id=order.id,
        amount=order.total_price,
        payment_status="success",
        external_txn_id=payment.external_txn_id if hasattr(payment, 'external_txn_id') else None
    )
    db.add(payment_record)

    order.status = "paid"
    order.paid_at = datetime.now()
    db.commit()

    return {
        "message": f"Order {order.id} marked as paid. Use /shipment/process/{order.id} to ship.",
        "payment_id": payment_record.id
    }


# Подтверждение продавцом, что товар отправлен
@router.post("/mark_shipped/{order_id}")
def mark_as_shipped(
        order_id: int,
        seller: User = Depends(get_current_seller),
        db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    product = db.query(Product).filter(Product.id == order.product_id).first()
    if not product or product.seller_id != seller.id:
        raise HTTPException(status_code=403, detail="Access denied: you are not the seller of this product")

    if order.status != "paid":
        raise HTTPException(status_code=400, detail="Order not paid yet")
    if order.status == "shipped":
        raise HTTPException(status_code=400, detail="Already shipped")

    order.status = "shipped"
    order.shipped_at = datetime.now()

    shipment = db.query(Shipment).filter(Shipment.order_id == order_id).first()
    if not shipment:
        shipment = Shipment(order_id=order_id, shipped_at=datetime.now())
        db.add(shipment)
    else:
        shipment.shipped_at = datetime.now()

    db.commit()
    return {"message": "Order marked as shipped"}