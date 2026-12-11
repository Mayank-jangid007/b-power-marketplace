# Marketplace products: listing, search, category filter, details
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from ..database import get_db
from .. import models

router = APIRouter(prefix="/api", tags=["products"])


def product_out(p: models.Product):
    # Product ko frontend ke liye saaf shape me badlo
    discount = round((p.mrp - p.price) / p.mrp * 100) if p.mrp > p.price else 0
    return {
        "id": p.id, "name": p.name, "description": p.description,
        "image_url": p.image_url, "price": p.price, "mrp": p.mrp,
        "discount_percent": discount,
        "stock": p.inventory.stock if p.inventory else 0,
        "vendor": p.vendor.shop_name if p.vendor else None,
        "vendor_id": p.vendor_id,
        "category": p.category.name if p.category else None,
        "category_id": p.category_id,
    }


@router.get("/products")
def list_products(q: str = "", category_id: int = 0, db: Session = Depends(get_db)):
    # Sirf approved vendor ke products dikhao
    query = db.query(models.Product).join(models.Vendor).filter(
        models.Vendor.status == "approved").options(
        joinedload(models.Product.vendor), joinedload(models.Product.category),
        joinedload(models.Product.inventory))
    if q:
        query = query.filter(models.Product.name.ilike(f"%{q}%"))
    if category_id:
        query = query.filter(models.Product.category_id == category_id)
    return [product_out(p) for p in query.all()]


@router.get("/products/{product_id}")
def product_detail(product_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Product, product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    return product_out(p)


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    return [{"id": c.id, "name": c.name} for c in db.query(models.Category).all()]
