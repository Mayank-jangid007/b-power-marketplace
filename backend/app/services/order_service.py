# Order banane ka logic: vendor-wise splitting + commission (bonus task)
from fastapi import HTTPException
from sqlalchemy.orm import Session
from .. import models

COMMISSION_RATE = 0.10  # platform har sale par 10% leta hai


def place_order(db: Session, customer, items, payment_method: str):
    try:
        return _place_order(db, customer, items, payment_method)
    except Exception:
        db.rollback()  # error aaye to aadha order/stock change wapas lo
        raise


def _place_order(db: Session, customer, items, payment_method: str):
    # Cart ke har item ko check karo: product hai? stock hai?
    order = models.Order(customer_id=customer.id, total=0, status="placed")
    db.add(order)
    db.flush()  # order.id mil jaye bina commit kiye
    total = 0
    vendor_groups = {}  # vendor_id -> us vendor ke items (order splitting)
    for item in items:
        product = db.get(models.Product, item.product_id)
        if not product:
            raise HTTPException(404, f"Product {item.product_id} not found")
        stock = product.inventory.stock if product.inventory else 0
        if stock < item.qty:
            raise HTTPException(400, f"Insufficient stock for '{product.name}' (available: {stock})")
        product.inventory.stock -= item.qty  # stock ghatao
        line = models.OrderItem(
            order_id=order.id, product_id=product.id,
            vendor_id=product.vendor_id, qty=item.qty, price=product.price,
        )
        db.add(line)
        db.flush()
        # Commission record: platform ka 10% hissa
        db.add(models.Commission(
            order_item_id=line.id, vendor_id=product.vendor_id,
            amount=round(product.price * item.qty * COMMISSION_RATE, 2),
            rate=COMMISSION_RATE,
        ))
        total += product.price * item.qty
        vendor_groups.setdefault(product.vendor_id, []).append(line)
    order.total = round(total, 2)
    # Payment record (demo: COD/UPI, status pending)
    db.add(models.Payment(order_id=order.id, amount=order.total,
                          method=payment_method, status="pending"))
    db.commit()
    db.refresh(order)
    return order, vendor_groups
