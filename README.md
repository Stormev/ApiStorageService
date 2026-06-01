# API сервис управления заказами и доставкой (маркетплейс)

## Описание проекта

Backend-API для автоматизации процессов маркетплейса: управление товарами, создание заказов, подтверждение оплаты, отгрузка товаров, учёт движения на складе и доставка. Реализована ролевая модель (покупатель, продавец, сотрудник склада), аутентификация по токену, интеграция с платёжным сервисом ЮMoney.

## Технологический стек

- **Python** 3.10+
- **FastAPI** – веб-фреймворк
- **SQLAlchemy** 2.0 – ORM
- **PostgreSQL** – база данных (порт по умолчанию 5433)
- **Pydantic** – валидация данных
- **yoomoney** – SDK для работы с ЮMoney (опционально)

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/your-repo/marketplace-api.git
cd marketplace-api
2. Создание виртуального окружения и установка зависимостей
bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

pip install -r requirements.txt
3. Настройка переменных окружения
Создайте файл .env в корне проекта:

env
# PostgreSQL
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5433
DB_NAME=apistorageservice
DATABASE_URL=postgresql://postgres:your_password@localhost:5433/apistorageservice

# ЮMoney (опционально)
YOOMONEY_ACCESS_TOKEN=your_yoomoney_token
4. Запуск PostgreSQL и создание БД
Убедитесь, что PostgreSQL запущен. Выполните скрипт для создания базы данных:

bash
python create_db.py
5. Создание таблиц и тестовых пользователей
bash
python -c "from database import create_tables; create_tables()"
python add_test_user.py
6. Запуск сервера
bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
API будет доступно: http://localhost:8000
Swagger документация: http://localhost:8000/docs

Тестовые токены
Роль	Токен
Продавец (seller)	seller-token-123
Покупатель (buyer)	buyer-token-456
Склад (warehouse)	warehouse-token-542
Основные API эндпоинты
Роль	Метод	Эндпоинт	Описание
Публичный	GET	/products/	Список всех товаров
Покупатель	POST	/buyer/orders	Создать заказ (тело: product_uuid, quantity, shipping_address)
GET	/buyer/orders	Список своих заказов
GET	/buyer/payments	История платежей
Продавец	POST	/seller/products	Добавить товар
GET	/seller/products/all	Список своих товаров
POST	/seller/confirm_payment_manual	Подтвердить оплату заказа
POST	/seller/mark_shipped/{order_id}	Отметить заказ отправленным
Склад	POST	/warehouse/arrival	Приход товара (query: product_id, quantity, warehouse_id)
POST	/warehouse/confirm/{order_id}	Подтвердить доставку покупателю
GET	/warehouse/products/{warehouse_id}	Остатки на складе
Отправка	POST	/shipment/process/{order_id}	Автоматическая отправка товара (опционально ?warehouse_id=)
Тестирование
В проекте имеются скрипты для проверки функциональности:

test_create_products.py – создание случайных товаров продавцом

test_create_orders.py – создание заказов покупателем

run_all_tests.py – последовательный запуск всех тестов

Пример запуска (предварительно сервер должен быть запущен):

bash
python test_create_products.py 3
python test_create_orders.py 2
Структура проекта
text
.
├── api/                     # Роутеры по ролям
├── models/                  # SQLAlchemy модели
├── schemas/                 # Pydantic схемы
├── utils/                   # Вспомогательные модули (check_payment.py)
├── database.py              # Подключение к БД, сессии
├── main.py                  # Точка входа
├── create_db.py             # Создание БД PostgreSQL
├── add_test_user.py         # Добавление тестовых пользователей
├── requirements.txt
├── .env
└── README.md
