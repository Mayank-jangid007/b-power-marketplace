# Register + Login routes
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import hash_password, verify_password, create_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    # Email pehle se hai to error
    if db.query(models.User).filter_by(email=data.email).first():
        raise HTTPException(400, "Email already registered")
    if data.role not in ("customer", "vendor"):
        raise HTTPException(400, "Role must be customer or vendor")
    user = models.User(name=data.name, email=data.email,
                       password_hash=hash_password(data.password), role=data.role)
    db.add(user)
    db.flush()
    if data.role == "vendor":
        # Vendor register = dukaan bhi banti hai, admin approve karega (pending)
        db.add(models.Vendor(user_id=user.id,
                             shop_name=data.shop_name or f"{data.name}'s Shop",
                             status="pending"))
    db.commit()
    return {"token": create_token(user),
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}


@router.post("/login")
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(email=data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"token": create_token(user),
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}
