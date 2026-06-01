from database import get_db
from models.warehouse import Warehouse
from database import SessionLocal

db = SessionLocal()

# id = Column(Integer, primary_key=True, index=True)
# name = Column(String, nullable=False)
# address = Column(String)

if db.query(Warehouse).count() == 0:
    one = Warehouse(
        name="Warehouse 1",
        address="Moscow-Arbat-Building#5"
    )
    two = Warehouse(
        name="Warehouse 2",
        address="Kursk-Center-Building#12"
    )
    db.add_all([one, two])
    db.commit()
    print("Test warehouse created")
else:
    print("Warehouse already exist")

db.close()