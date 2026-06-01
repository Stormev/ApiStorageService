from fastapi import HTTPException, Depends, Header
from sqlalchemy.orm import Session
from database import get_db
from models.user import User


def get_current_user(
    token: str = Header(..., alias="Authorization"),
    db: Session = Depends(get_db)
):
    # Authorization: Bearer <token>
    if token.startswith("Bearer "):
        token = token[7:]
    user = db.query(User).filter(User.token == token).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


def get_current_employee(current_user: User = Depends(get_current_user)):
    if current_user.role != "warehouse":
        raise HTTPException(status_code=403, detail="only employee allowed")
    return current_user


def get_current_seller(current_user: User = Depends(get_current_user)):
    if current_user.role != "seller":
        raise HTTPException(status_code=403, detail="only sellers allowed")
    return current_user


def get_current_buyer(current_user: User = Depends(get_current_user)):
    if current_user.role != "buyer":
        raise HTTPException(status_code=403, detail="only buyers allowed")
    return current_user