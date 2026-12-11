# Vendor dashboard: apne products CRUD + apne orders
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import require_role
from .product_routes import product_out

router = APIRouter(prefix="/api/vendor", tags=["vendor"])


def my_vendor(db, user):
    vendor = db.query(models.Vendor).filter_by(user_id=user.id).first()
    if not vendor:
        raise HTTPException(404, "Vendor profile not found")
    return vendor


@router.get("/me")
def vendor_me(db: Session = Depends(get_db), user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    return {"id": v.id, "shop_name": v.shop_name, "status": v.status}


@router.get("/products")
def my_products(db: Session = Depends(get_db), user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    return [product_out(p) for p in v.products]


@router.post("/products")
def add_product(data: schemas.ProductIn, db: Session = Depends(get_db),
                user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    if v.status != "approved":
        raise HTTPException(403, "Admin approval is pending")
    if not db.get(models.Category, data.category_id):
        raise HTTPException(400, "Category not found")
    p = models.Product(name=data.name, description=data.description,
                       image_url=data.image_url, price=data.price, mrp=data.mrp,
                       category_id=data.category_id, vendor_id=v.id)
    db.add(p)
    db.flush()
    db.add(models.Inventory(product_id=p.id, stock=data.stock))
    db.commit()
    db.refresh(p)
    return product_out(p)


@router.put("/products/{product_id}")
def edit_product(product_id: int, data: schemas.ProductIn, db: Session = Depends(get_db),
                 user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    p = db.get(models.Product, product_id)
    if not p or p.vendor_id != v.id:
        raise HTTPException(404, "Product not found")
    if not db.get(models.Category, data.category_id):
        raise HTTPException(400, "Category not found")
    p.name, p.description, p.image_url = data.name, data.description, data.image_url
    p.price, p.mrp, p.category_id = data.price, data.mrp, data.category_id
    if p.inventory:
        p.inventory.stock = data.stock
    else:
        db.add(models.Inventory(product_id=p.id, stock=data.stock))
    db.commit()
    return product_out(p)


@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db),
                   user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    p = db.get(models.Product, product_id)
    if not p or p.vendor_id != v.id:
        raise HTTPException(404, "Product not found")
    if db.query(models.OrderItem).filter_by(product_id=p.id).first():
        raise HTTPException(400, "This product has orders and cannot be deleted")
    if p.inventory:
        db.delete(p.inventory)
    db.delete(p)
    db.commit()
    return {"deleted": product_id}


@router.get("/orders")
def vendor_orders(db: Session = Depends(get_db), user=Depends(require_role("vendor"))):
    # Sirf is vendor ke items wale orders (splitting ka fayda)
    v = my_vendor(db, user)
    items = db.query(models.OrderItem).filter_by(vendor_id=v.id)\
        .order_by(models.OrderItem.id.desc()).all()
    return [{
        "item_id": i.id, "order_id": i.order_id,
        "product": i.product.name if i.product else None,
        "qty": i.qty, "price": i.price, "status": i.status,
    } for i in items]


@router.put("/order-items/{item_id}/status")
def update_item_status(item_id: int, data: schemas.StatusIn,
                       db: Session = Depends(get_db),
                       user=Depends(require_role("vendor"))):
    v = my_vendor(db, user)
    item = db.get(models.OrderItem, item_id)
    if not item or item.vendor_id != v.id:
        raise HTTPException(404, "Order item not found")
    if data.status not in ("placed", "shipped", "delivered", "cancelled"):
        raise HTTPException(400, "Invalid status")
    item.status = data.status
    db.commit()
    return {"item_id": item.id, "status": item.status}
