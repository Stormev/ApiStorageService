import requests
import random
import uuid
import sys

BASE_URL = "http://localhost:8000"
SELLER_TOKEN = "seller-token-123"


def random_product():
    return {
        "uuid": str(uuid.uuid4()),
        "name": f"Товар_{random.randint(1, 9999)}",
        "description": " ".join([f"слово{random.randint(1,100)}" for _ in range(5)]),
        "price": round(random.uniform(10, 10000), 2),
        "quantity_available": random.randint(1, 100)
    }


def check_server():
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=3)
        return resp.status_code == 200
    except requests.exceptions.ConnectionError:
        return False


def test_add_products(count=5):
    if not check_server():
        print("!!! сервер не доступен. Убедитесь, что приложение запущено: uvicorn main:app --reload")
        return

    headers = {"Authorization": f"Bearer {SELLER_TOKEN}"}
    created = 0
    for i in range(count):
        product = random_product()
        try:
            resp = requests.post(f"{BASE_URL}/seller/products", json=product, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                print(f" родукт {i+1} создан: {data['name']} (id={data['id']}, uuid={data['uuid']})")
                created += 1
            else:
                print(f"!!! ошибка {resp.status_code}: {resp.text}")
        except requests.exceptions.RequestException as e:
            print(f"!!! ошибка сети при создании продукта {i+1}: {e}")
    print(f"\nсоздано продуктов: {created} из {count}")


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    test_add_products(count)