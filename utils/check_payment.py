import os
import logging
from typing import Tuple, Optional
from sqlalchemy.orm import Session
from yoomoney import Client
from dotenv import load_dotenv
from database import SessionLocal
from models.payment import Payment

load_dotenv()

logger = logging.getLogger(__name__)
YOOMONEY_ACCESS_TOKEN = os.getenv("YOOMONEY_ACCESS_TOKEN")
if not YOOMONEY_ACCESS_TOKEN:
    logger.warning("YOOMONEY_ACCESS_TOKEN not set")

yoomoney_client = Client(YOOMONEY_ACCESS_TOKEN)


def check_payment(order_id: int, amount: float, db: Session = None) -> Tuple[bool, Optional[str]]:
    # 1 проверка в БД (ручные платежи)
    if db is None:
        local_db = SessionLocal()
    else:
        local_db = db
    try:
        payment = local_db.query(Payment).filter(
            Payment.order_id == order_id,
            Payment.payment_status == "success"
        ).first()
        if payment:
            logger.info(f"Платёж для заказа {order_id} найден в БД. ID: {payment.id}")
            return True, payment.external_txn_id
    finally:
        if db is None:
            local_db.close()

    # 2 если в БД нет -  ЮMoney
    try:
        label = f"order_{order_id}"
        history = yoomoney_client.operation_history(label=label)
        if not history.operations:
            logger.info(f"Операций с меткой '{label}' не найдено")
            return False, None

        for operation in history.operations:
            if (operation.status == "success" and
                operation.direction == "in" and
                operation.amount >= amount):
                logger.info(f"ЮMoney оплата для заказа {order_id} найдена. ID: {operation.operation_id}")
                return True, operation.operation_id
        return False, None
    except Exception as e:
        logger.error(f"Ошибка при проверке ЮMoney для заказа {order_id}: {e}")
        return False, None