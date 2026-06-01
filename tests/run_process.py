import requests
import random

BASE_URL = "http://localhost:8000"
SELLER_TOKEN = "seller-token-123"
BUYER_TOKEN = "buyer-token-456"


def get_any_order():
    headers = {"Authorization": f"Bearer {BUYER_TOKEN}"}
    resp = requests.get(f"{BASE_URL}/buyer/orders", headers=headers)
    if resp.status_code != 200:
        return None
    orders = resp.json()
    # Ищем заказ в статусе paid (уже оплачен, но не отправлен)
    for o in orders:
        if o["status"] == "paid":
            return o
    return None


def create_paid_order():
    # список товаров
    resp = requests.get(f"{BASE_URL}/products/")
    if resp.status_code != 200 or not resp.json():
        print("Нет товаров. Сначала запустите test_create_products.py")
        return None
    product = random.choice(resp.json())
    if product["quantity_available"] < 1:
        product["quantity_available"] = 1
    quantity = 1
    order_data = {
        "product_id": product["id"],
        "quantity": quantity,
        "shipping_address": f"Ship test address {random.randint(1,1000)}"
    }
    buyer_headers = {"Authorization": f"Bearer {BUYER_TOKEN}"}
    resp = requests.post(f"{BASE_URL}/buyer/orders", json=order_data, headers=buyer_headers)
    if resp.status_code != 200:
        print(f"Не удалось создать заказ: {resp.text}")
        return None
    order = resp.json()
    order_id = order["id"]
    # Ручное подтверждение оплаты (создание Payment)
    seller_headers = {"Authorization": f"Bearer {SELLER_TOKEN}"}
    payment_data = {"order_id": order_id, "external_txn_id": f"manual_{random.randint(1000,9999)}"}
    resp_pay = requests.post(f"{BASE_URL}/seller/confirm_payment_manual", json=payment_data, headers=seller_headers)
    if resp_pay.status_code != 200:
        print(f"Не удалось подтвердить оплату: {resp_pay.text}")
        return None
    # Заказ теперь в статусе paid
    return order


def test_shipment():
    # 1 получить заказ в статусе paid
    order = get_any_order()
    if not order:
        print("Создаём новый оплаченный заказ...")
        order = create_paid_order()
        if not order:
            print("Не удалось подготовить заказ для отправки.")
            return
    order_id = order["id"]
    headers = {"Authorization": f"Bearer {SELLER_TOKEN}"}   # или buyer_token
    resp = requests.post(f"{BASE_URL}/shipment/process/{order_id}", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"Товар отправлен. Заказ {order_id}, payment_record_id={data.get('payment_record_id')}")
    else:
        print(f"!!! Ошибка отправки {resp.status_code}: {resp.text}")


if __name__ == "__main__":
    test_shipment()