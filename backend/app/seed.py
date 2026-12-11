# Demo data: 2 vendor, 6 product, 5 comparison product (PDF sample)
# Server start par ye demo data ensure karta hai (self-heal):
# agar koi demo vendor reject ho gaya ya product delete ho gaya to wapas aa jata hai,
# taaki live site kabhi khali na dikhe. Asli user data ko haath nahi lagata.
from sqlalchemy.orm import Session
from . import models
from .auth import hash_password

IMG = "https://placehold.co/400x300?text="

DEMO_USERS = [
    ("Admin", "admin@demo.com", "admin123", "admin"),
    ("Ramesh Gupta", "vendor1@demo.com", "vendor123", "vendor"),
    ("Priya Sharma", "vendor2@demo.com", "vendor123", "vendor"),
    ("Demo Customer", "customer@demo.com", "customer123", "customer"),
]
DEMO_VENDORS = [("vendor1@demo.com", "FreshKart Store"),
                ("vendor2@demo.com", "DailyNeeds Hub")]
DEMO_PRODUCTS = [
    # naam, description, price, mrp, vendor email, category, stock
    ("Amul Toned Milk 500ml", "Fresh toned milk", 34, 36, "vendor1@demo.com", "Dairy", 50),
    ("Tata Salt 1kg", "Iodised salt", 28, 30, "vendor1@demo.com", "Grocery", 80),
    ("Aashirvaad Atta 5kg", "Whole wheat atta", 265, 290, "vendor1@demo.com", "Grocery", 25),
    ("Fortune Sunflower Oil 1L", "Refined oil", 145, 160, "vendor2@demo.com", "Grocery", 40),
    ("Maggi Noodles 70g", "Masala noodles", 14, 15, "vendor2@demo.com", "Snacks", 120),
    ("Britannia Bread 400g", "Whole wheat bread", 30, 35, "vendor2@demo.com", "Snacks", 30),
]
COMPARE_DATA = [
    # naam, Blinkit price, Zepto price, MRP
    ("Amul Milk 500ml", 34, 32, 36),
    ("Tata Salt 1kg", 28, 26, 30),
    ("Aashirvaad Atta 5kg", 265, 259, 290),
    ("Fortune Oil 1L", 145, 149, 160),
    ("Maggi 70g", 14, 15, 15),
]


def seed(db: Session):
    # --- Demo users: na ho to banao, password hash purana (slow) ho to refresh karo ---
    users = {}
    for name, email, password, role in DEMO_USERS:
        user = db.query(models.User).filter_by(email=email).first()
        if not user:
            user = models.User(name=name, email=email,
                               password_hash=hash_password(password), role=role)
            db.add(user)
            db.flush()
        elif "$" in user.password_hash and not user.password_hash.split("$")[0].isdigit():
            # Purana 100k-round hash login slow karta tha, naya fast hash lagao
            user.password_hash = hash_password(password)
        users[email] = user

    # --- Demo vendors: hamesha approved rakho (marketplace khali na dikhe) ---
    vendors = {}
    for email, shop in DEMO_VENDORS:
        vendor = db.query(models.Vendor).filter_by(user_id=users[email].id).first()
        if not vendor:
            vendor = models.Vendor(user_id=users[email].id, shop_name=shop, status="approved")
            db.add(vendor)
            db.flush()
        vendor.status = "approved"
        vendors[email] = vendor

    # --- Categories ---
    cats = {}
    for name in ("Grocery", "Dairy", "Snacks"):
        cat = db.query(models.Category).filter_by(name=name).first()
        if not cat:
            cat = models.Category(name=name)
            db.add(cat)
            db.flush()
        cats[name] = cat

    # --- Demo products: delete ho gaye ho to wapas banao ---
    for name, desc, price, mrp, email, cat, stock in DEMO_PRODUCTS:
        exists = db.query(models.Product).filter_by(
            name=name, vendor_id=vendors[email].id).first()
        if exists:
            if not exists.inventory:  # stock row gayab ho to wapas lagao
                db.add(models.Inventory(product_id=exists.id, stock=stock))
            continue
        p = models.Product(name=name, description=desc, price=price, mrp=mrp,
                           image_url=IMG + name.split()[0],
                           vendor_id=vendors[email].id, category_id=cats[cat].id)
        db.add(p)
        db.flush()
        db.add(models.Inventory(product_id=p.id, stock=stock))

    # --- Price comparison platforms + PDF sample data ---
    platforms = {}
    for name in ("Blinkit", "Zepto"):
        platform = db.query(models.Platform).filter_by(name=name).first()
        if not platform:
            platform = models.Platform(name=name)
            db.add(platform)
            db.flush()
        platforms[name] = platform
    for name, b_price, z_price, mrp in COMPARE_DATA:
        cp = db.query(models.CompareProduct).filter_by(name=name).first()
        if not cp:
            cp = models.CompareProduct(name=name, image_url=IMG + name.split()[0])
            db.add(cp)
            db.flush()
        for platform_name, price in (("Blinkit", b_price), ("Zepto", z_price)):
            exists = db.query(models.ProductPrice).filter_by(
                product_id=cp.id, platform_id=platforms[platform_name].id).first()
            if not exists:
                db.add(models.ProductPrice(
                    product_id=cp.id, platform_id=platforms[platform_name].id,
                    price=price, mrp=mrp, available=True, source="seed"))
    db.commit()
