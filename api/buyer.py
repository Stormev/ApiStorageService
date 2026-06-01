from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, Product, Order, Payment
from schemas import OrderCreate, OrderOut, PaymentOut
from .auth import get_current_buyer

router = APIRouter(prefix="/buyer", tags=["Buyer"])


@router.post("/orders", response_model=OrderOut)
def create_order(
    order: OrderCreate,
    buyer: User = Depends(get_current_buyer),
    db: Session = Depends(get_db)
):
    # Поиск товара по UUID
    product = db.query(Product).filter(Product.uuid == order.product_uuid).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.quantity_available < order.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock")

    total = product.price * order.quantity
    db_order = Order(
        buyer_id=buyer.id,
        shipping_address=order.shipping_address,
        product_id=product.id,
        quantity=order.quantity,
        total_price=total,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)


    return OrderOut(
        id=db_order.id,
        buyer_id=db_order.buyer_id,
        product_id=db_order.product_id,
        shipping_address=db_order.shipping_address,
        quantity=db_order.quantity,
        total_price=db_order.total_price,
        status=db_order.status,
        created_at=db_order.created_at,
        paid_at=db_order.paid_at,
        shipped_at=db_order.shipped_at
    )


@router.get("/orders", response_model=list[OrderOut])
def list_my_orders(
    buyer: User = Depends(get_current_buyer),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.buyer_id == buyer.id).all()
    result = []
    for order in orders:
        result.append(OrderOut(
            id=order.id,
            buyer_id=order.buyer_id,
            product_id=order.product_id,
            shipping_address=order.shipping_address,
            quantity=order.quantity,
            total_price=order.total_price,
            status=order.status,
            created_at=order.created_at,
            paid_at=order.paid_at,
            shipped_at=order.shipped_at
        ))
    return result


@router.get("/payments", response_model=list[PaymentOut])
def list_my_payments(
    buyer: User = Depends(get_current_buyer),
    db: Session = Depends(get_db)
):
    payments = db.query(Payment).join(Order).filter(Order.buyer_id == buyer.id).all()
    return payments