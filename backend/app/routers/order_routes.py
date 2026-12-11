# Customer orders: checkout + order history
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import require_role
from ..services.order_service import place_order

router = APIRouter(prefix="/api/orders", tags=["orders"])


def order_out(o: models.Order):
    return {
        "id": o.id, "total": o.total, "status": o.status,
        "created_at": o.created_at.isoformat() if o.created_at else None,
        "items": [{
            "product": i.product.name if i.product else None,
            "qty": i.qty, "price": i.price,
            "vendor_id": i.vendor_id, "status": i.status,
        } for i in o.items],
    }


@router.post("")
def checkout(data: schemas.CheckoutIn, db: Session = Depends(get_db),
             user=Depends(require_role("customer", "admin"))):
    # Order banao, vendor-wise split + commission service layer me hota hai
    order, groups = place_order(db, user, data.items, data.payment_method)
    result = order_out(order)
    result["vendor_split"] = {str(v): round(sum(i.price * i.qty for i in items), 2)
                              for v, items in groups.items()}
    return result


@router.get("/mine")
def my_orders(db: Session = Depends(get_db),
              user=Depends(require_role("customer", "admin"))):
    orders = db.query(models.Order).filter_by(customer_id=user.id)\
        .order_by(models.Order.id.desc()).all()
    return [order_out(o) for o in orders]
