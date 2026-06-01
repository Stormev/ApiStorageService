from database import SessionLocal
from models.user import User

db = SessionLocal()

if db.query(User).count() == 0:
    seller = User(
        email="seller@example.com",
        role="seller",
        token="seller-token-123"
    )
    buyer = User(
        email="buyer@example.com",
        role="buyer",
        token="buyer-token-456"
    )
    employee = User(
        email="employee@example.com",
        role="warehouse",
        token="warehouse-token-542"
    )
    db.add_all([seller, buyer, employee])
    db.commit()
    print("Test users created")
else:
    print("Users already exist")

db.close()