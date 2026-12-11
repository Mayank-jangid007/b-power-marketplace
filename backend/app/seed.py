# Demo data: 2 vendor, 16 product, 10 comparison product (PDF sample + extra)
# Server start par ye demo data ensure karta hai (self-heal):
# agar koi demo vendor reject ho gaya ya product delete ho gaya to wapas aa jata hai,
# taaki live site kabhi khali na dikhe. Asli user data ko haath nahi lagata.
# Product images: Open Food Facts / Wikimedia Commons ke stable public URL.
from sqlalchemy.orm import Session
from . import models
from .auth import hash_password

OFF = "https://images.openfoodfacts.org/images/products/"
IMG = {
    "milk": OFF + "890/126/226/0121/front_en.52.400.jpg",
    "salt": "https://upload.wikimedia.org/wikipedia/commons/4/43/Iodized_salt_packet.jpg",
    "atta": OFF + "890/172/501/6838/front_en.7.400.jpg",
    "oil": OFF + "890/600/728/0242/front_en.18.400.jpg",
    "maggi": OFF + "890/105/801/7687/front_en.13.400.jpg",
    "bread": OFF + "890/106/333/8593/front_en.3.400.jpg",
    "butter": OFF + "890/126/201/0016/front_en.53.400.jpg",
    "curd": OFF + "890/164/802/2169/front_en.15.400.jpg",
    "tea": OFF + "890/105/200/5062/front_en.3.400.jpg",
    "coffee": OFF + "611/101/890/3161/front_fr.48.400.jpg",
    "cola": OFF + "544/900/005/4227/front_en.563.400.jpg",
    "parle": OFF + "890/171/913/4845/front_en.11.400.jpg",
    "bhujia": OFF + "890/400/440/0731/front_en.28.400.jpg",
    "banana": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/Bunch_of_bananas_on_sale.jpg/960px-Bunch_of_bananas_on_sale.jpg",
    "tomato": "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ee/Fresh_Tomatoes_for_sale.jpg/960px-Fresh_Tomatoes_for_sale.jpg",
    "onion": "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/dd/Red_Onions.jpg/960px-Red_Onions.jpg",
}

DEMO_USERS = [
    ("Admin", "admin@demo.com", "admin123", "admin"),
    ("Ramesh Gupta", "vendor1@demo.com", "vendor123", "vendor"),
    ("Priya Sharma", "vendor2@demo.com", "vendor123", "vendor"),
    ("Demo Customer", "customer@demo.com", "customer123", "customer"),
]
DEMO_VENDORS = [("vendor1@demo.com", "FreshKart Store"),
                ("vendor2@demo.com", "DailyNeeds Hub")]
CATEGORIES = ("Grocery", "Dairy", "Snacks", "Beverages", "Fruits & Vegetables")
DEMO_PRODUCTS = [
    # naam, description, price, mrp, vendor email, category, stock, image key
    ("Amul Toned Milk 500ml", "Fresh toned milk", 34, 36, "vendor1@demo.com", "Dairy", 50, "milk"),
    ("Tata Salt 1kg", "Iodised salt", 28, 30, "vendor1@demo.com", "Grocery", 80, "salt"),
    ("Aashirvaad Atta 5kg", "Whole wheat atta", 265, 290, "vendor1@demo.com", "Grocery", 25, "atta"),
    ("Fortune Sunflower Oil 1L", "Refined oil", 145, 160, "vendor2@demo.com", "Grocery", 40, "oil"),
    ("Maggi Noodles 70g", "Masala noodles", 14, 15, "vendor2@demo.com", "Snacks", 120, "maggi"),
    ("Britannia Bread 400g", "Whole wheat bread", 30, 35, "vendor2@demo.com", "Snacks", 30, "bread"),
    ("Amul Butter 100g", "Pasteurised butter", 62, 66, "vendor1@demo.com", "Dairy", 45, "butter"),
    ("Mother Dairy Curd 400g", "Classic dahi cup", 35, 40, "vendor2@demo.com", "Dairy", 35, "curd"),
    ("Tata Tea Gold 500g", "Assam tea leaves", 265, 285, "vendor1@demo.com", "Beverages", 30, "tea"),
    ("Nescafe Classic 90g", "Instant coffee jar", 175, 190, "vendor2@demo.com", "Beverages", 25, "coffee"),
    ("Coca-Cola 750ml", "Chilled soft drink bottle", 40, 45, "vendor2@demo.com", "Beverages", 60, "cola"),
    ("Parle-G Gold 800g", "Glucose biscuits family pack", 85, 100, "vendor1@demo.com", "Snacks", 55, "parle"),
    ("Haldiram Aloo Bhujia 400g", "Spicy potato sev", 99, 115, "vendor2@demo.com", "Snacks", 40, "bhujia"),
    ("Fresh Banana (1 dozen)", "Robusta bananas", 60, 72, "vendor1@demo.com", "Fruits & Vegetables", 30, "banana"),
    ("Tomato 1kg", "Fresh desi tomatoes", 42, 55, "vendor2@demo.com", "Fruits & Vegetables", 35, "tomato"),
    ("Onion 1kg", "Red onions", 38, 48, "vendor1@demo.com", "Fruits & Vegetables", 50, "onion"),
]
COMPARE_DATA = [
    # naam, Blinkit price, Zepto price, MRP, image key (source hamesha "seed")
    ("Amul Milk 500ml", 34, 32, 36, "milk"),
    ("Tata Salt 1kg", 28, 26, 30, "salt"),
    ("Aashirvaad Atta 5kg", 265, 259, 290, "atta"),
    ("Fortune Oil 1L", 145, 149, 160, "oil"),
    ("Maggi 70g", 14, 15, 15, "maggi"),
    ("Amul Butter 100g", 62, 60, 66, "butter"),
    ("Tata Tea Gold 500g", 265, 255, 285, "tea"),
    ("Parle-G Gold 800g", 85, 82, 100, "parle"),
    ("Coca-Cola 750ml", 40, 38, 45, "cola"),
    ("Fresh Banana (1 dozen)", 60, 65, 72, "banana"),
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
    for name in CATEGORIES:
        cat = db.query(models.Category).filter_by(name=name).first()
        if not cat:
            cat = models.Category(name=name)
            db.add(cat)
            db.flush()
        cats[name] = cat

    # --- Demo products: delete ho gaye ho to wapas banao, image purani ho to update karo ---
    for name, desc, price, mrp, email, cat, stock, img in DEMO_PRODUCTS:
        exists = db.query(models.Product).filter_by(
            name=name, vendor_id=vendors[email].id).first()
        if exists:
            exists.image_url = IMG[img]  # placeholder image asli photo se badlo
            if not exists.inventory:  # stock row gayab ho to wapas lagao
                db.add(models.Inventory(product_id=exists.id, stock=stock))
            continue
        p = models.Product(name=name, description=desc, price=price, mrp=mrp,
                           image_url=IMG[img],
                           vendor_id=vendors[email].id, category_id=cats[cat].id)
        db.add(p)
        db.flush()
        db.add(models.Inventory(product_id=p.id, stock=stock))

    # --- Price comparison platforms + seed data ---
    platforms = {}
    for name in ("Blinkit", "Zepto"):
        platform = db.query(models.Platform).filter_by(name=name).first()
        if not platform:
            platform = models.Platform(name=name)
            db.add(platform)
            db.flush()
        platforms[name] = platform
    for name, b_price, z_price, mrp, img in COMPARE_DATA:
        cp = db.query(models.CompareProduct).filter_by(name=name).first()
        if not cp:
            cp = models.CompareProduct(name=name, image_url=IMG[img])
            db.add(cp)
            db.flush()
        else:
            cp.image_url = IMG[img]
        for platform_name, price in (("Blinkit", b_price), ("Zepto", z_price)):
            exists = db.query(models.ProductPrice).filter_by(
                product_id=cp.id, platform_id=platforms[platform_name].id).first()
            if not exists:
                db.add(models.ProductPrice(
                    product_id=cp.id, platform_id=platforms[platform_name].id,
                    price=price, mrp=mrp, available=True, source="seed"))
    db.commit()
