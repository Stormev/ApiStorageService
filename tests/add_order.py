import requests
import random

BASE_URL = "http://localhost:8000"
BUYER_TOKEN = "buyer-token-456"

PRODUCTS = [
    {"uuid": "a565b5f3-73af-4b42-a197-d8114baa2906", "quantity_available": 10},
    {"uuid": "fd70fe73-07b9-4676-a1f6-5363e4a6c77b", "quantity_available": 5},
    {"uuid": "61856db6-df11-4f27-a553-a24aa9a99501", "quantity_available": 3}
]


def get_products():
    return PRODUCTS


def random_order(product):
    available = product.get("quantity_available", 0)
    if available < 1:
        return None
    quantity = random.randint(1, min(available, 5))
    return {
        "product_uuid": product["uuid"],
        "quantity": quantity,
        "shipping_address": f"г. тест, ул. случайная, {random.randint(1, 100)}"
    }


def test_create_orders(count=3):
    products = get_products()
    if not products:
        print("нет товаров для заказа.")
        return

    headers = {"Authorization": f"Bearer {BUYER_TOKEN}"}
    created = 0
    random.shuffle(products)

    for product in products:
        if created >= count:
            break
        order_data = random_order(product)
        if not order_data:
            print(f"товар {product['uuid']} не имеет остатка, пропускаем")
            continue
        resp = requests.post(f"{BASE_URL}/buyer/orders", json=order_data, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            print(f"заказ {created+1}: товар id={data['product_id']} (uuid={product['uuid']}), "
                  f"кол-во={data['quantity']}, сумма={data['total_price']}")
            created += 1
        else:
            print(f"!!! ошибка {resp.status_code}: {resp.text}")


if __name__ == "__main__":
    test_create_orders(3)