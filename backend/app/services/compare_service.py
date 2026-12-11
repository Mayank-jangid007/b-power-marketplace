# Price comparison ka business logic (router se alag, clean architecture)
from sqlalchemy.orm import Session, joinedload
from .. import models


def search_products(db: Session, query: str = "", sort: str = "price_low"):
    # Naam se search karo, har product ki saari platform prices lao
    q = db.query(models.CompareProduct).options(
        joinedload(models.CompareProduct.prices).joinedload(models.ProductPrice.platform))
    if query:
        q = q.filter(models.CompareProduct.name.ilike(f"%{query}%"))
    results = []
    for product in q.all():
        prices = []
        for p in product.prices:
            # Discount % MRP se nikalo
            discount = round((p.mrp - p.price) / p.mrp * 100) if p.mrp > p.price else 0
            prices.append({
                "platform": p.platform.name,
                "price": p.price,
                "mrp": p.mrp,
                "discount_percent": discount,
                "available": p.available,
                "source": p.source,
                "updated_at": p.updated_at.isoformat() if p.updated_at else None,
            })
        if not prices:
            continue
        # Sabse sasti available price = lowest, bachat = sabse mehngi - sabse sasti
        available = [x for x in prices if x["available"]] or prices
        lowest = min(x["price"] for x in available)
        highest = max(x["price"] for x in available)
        for x in prices:
            x["is_lowest"] = x["available"] and x["price"] == lowest
        prices.sort(key=lambda x: x["price"])
        results.append({
            "id": product.id,
            "name": product.name,
            "image_url": product.image_url,
            "prices": prices,
            "lowest_price": lowest,
            "savings": round(highest - lowest, 2),
            "savings_percent": round((highest - lowest) / highest * 100) if highest else 0,
        })
    # Sort: price_low = sabse sasta pehle, price_high = ulta, savings = zyada bachat pehle
    if sort == "price_high":
        results.sort(key=lambda x: -x["lowest_price"])
    elif sort == "savings":
        results.sort(key=lambda x: -x["savings"])
    else:
        results.sort(key=lambda x: x["lowest_price"])
    return results
