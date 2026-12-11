# Task 1: Price comparison routes
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..services.compare_service import search_products

router = APIRouter(prefix="/api/compare", tags=["price-compare"])


@router.get("")
def compare(q: str = "", sort: str = "price_low", db: Session = Depends(get_db)):
    # ?q=milk&sort=price_low | price_high | savings
    return search_products(db, q, sort)
