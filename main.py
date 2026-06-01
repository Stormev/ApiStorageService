from fastapi import FastAPI
from database import engine, Base
from api.buyer import router as buyer_router
from api.seller import router as seller_router
from api.shipment import router as shipment_router
from api.warehouse import router as warehouse_router

app = FastAPI()


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


# Подключаем роутеры
app.include_router(buyer_router)
app.include_router(seller_router)
app.include_router(shipment_router)
app.include_router(warehouse_router)


@app.get("/")
def root():
    return {"message": "Marketplace API is running"}