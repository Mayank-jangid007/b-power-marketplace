# Admin: vendor approve/reject, products, categories, saare orders
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import require_role
from .product_routes import product_out
from .order_routes import order_out

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/vendors")
def all_vendors(db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    return [{
        "id": v.id, "shop_name": v.shop_name, "status": v.status,
        "owner": v.user.name if v.user else None,
        "email": v.user.email if v.user else None,
        "products": len(v.products),
    } for v in db.query(models.Vendor).all()]


@router.put("/vendors/{vendor_id}/{action}")
def vendor_action(vendor_id: int, action: str, db: Session = Depends(get_db),
                  user=Depends(require_role("admin"))):
    # action = approve | reject
    v = db.get(models.Vendor, vendor_id)
    if not v:
        raise HTTPException(404, "Vendor not found")
    if action not in ("approve", "reject"):
        raise HTTPException(400, "Action must be approve or reject")
    v.status = "approved" if action == "approve" else "rejected"
    db.commit()
    return {"id": v.id, "status": v.status}


@router.get("/products")
def all_products(db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    return [product_out(p) for p in db.query(models.Product).all()]


@router.delete("/products/{product_id}")
def admin_delete_product(product_id: int, db: Session = Depends(get_db),
                         user=Depends(require_role("admin"))):
    p = db.get(models.Product, product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    if db.query(models.OrderItem).filter_by(product_id=p.id).first():
        raise HTTPException(400, "This product has orders and cannot be deleted")
    if p.inventory:
        db.delete(p.inventory)
    db.delete(p)
    db.commit()
    return {"deleted": product_id}


@router.post("/categories")
def add_category(data: schemas.CategoryIn, db: Session = Depends(get_db),
                 user=Depends(require_role("admin"))):
    if db.query(models.Category).filter(models.Category.name.ilike(data.name.strip())).first():
        raise HTTPException(400, "Category already exists")
    c = models.Category(name=data.name)
    db.add(c)
    db.commit()
    return {"id": c.id, "name": c.name}


@router.get("/orders")
def all_orders(db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    orders = db.query(models.Order).order_by(models.Order.id.desc()).all()
    return [order_out(o) for o in orders]


@router.get("/commissions")
def commissions(db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    # Platform ne kul kitna commission kamaya (bonus ka proof)
    rows = db.query(models.Commission).all()
    return {"total_commission": round(sum(r.amount for r in rows), 2),
            "entries": len(rows)}
