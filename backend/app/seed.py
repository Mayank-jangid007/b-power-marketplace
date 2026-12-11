# Demo data: 2 vendor, 6 product, 5 comparison product (PDF sample)
# Server pehli baar chale to ye apne aap bhar jata hai
from sqlalchemy.orm import Session
from . import models
from .auth import hash_password

IMG = "https://placehold.co/400x300?text="


def seed(db: Session):
    if db.query(models.User).first():
        return  # data pehle se hai, dobara mat bharo

    # --- Users: 1 admin, 2 vendor, 1 customer ---
    admin = models.User(name="Admin", email="admin@demo.com",
                        password_hash=hash_password("admin123"), role="admin")
    v1_user = models.User(name="Ramesh Gupta", email="vendor1@demo.com",
                          password_hash=hash_password("vendor123"), role="vendor")
    v2_user = models.User(name="Priya Sharma", email="vendor2@demo.com",
                          password_hash=hash_password("vendor123"), role="vendor")
    customer = models.User(name="Demo Customer", email="customer@demo.com",
                           password_hash=hash_password("customer123"), role="customer")
    db.add_all([admin, v1_user, v2_user, customer])
    db.flush()

    # --- Vendors (dono approved, demo ready) ---
    fresh = models.Vendor(user_id=v1_user.id, shop_name="FreshKart Store", status="approved")
    daily = models.Vendor(user_id=v2_user.id, shop_name="DailyNeeds Hub", status="approved")
    db.add_all([fresh, daily])

    # --- Categories ---
    grocery = models.Category(name="Grocery")
    dairy = models.Category(name="Dairy")
    snacks = models.Category(name="Snacks")
    db.add_all([grocery, dairy, snacks])
    db.flush()

    # --- Marketplace products (6, dono vendor ke) ---
    products = [
        ("Amul Toned Milk 500ml", "Fresh toned milk", 34, 36, fresh, dairy, 50),
        ("Tata Salt 1kg", "Iodised salt", 28, 30, fresh, grocery, 80),
        ("Aashirvaad Atta 5kg", "Whole wheat atta", 265, 290, fresh, grocery, 25),
        ("Fortune Sunflower Oil 1L", "Refined oil", 145, 160, daily, grocery, 40),
        ("Maggi Noodles 70g", "Masala noodles", 14, 15, daily, snacks, 120),
        ("Britannia Bread 400g", "Whole wheat bread", 30, 35, daily, snacks, 30),
    ]
    for name, desc, price, mrp, vendor, cat, stock in products:
        p = models.Product(name=name, description=desc, price=price, mrp=mrp,
                           image_url=IMG + name.split()[0],
                           vendor_id=vendor.id, category_id=cat.id)
        db.add(p)
        db.flush()
        db.add(models.Inventory(product_id=p.id, stock=stock))

    # --- Price comparison: Blinkit vs Zepto (PDF sample data) ---
    blinkit = models.Platform(name="Blinkit")
    zepto = models.Platform(name="Zepto")
    db.add_all([blinkit, zepto])
    db.flush()
    compare_data = [
        # naam, Blinkit price, Zepto price, MRP
        ("Amul Milk 500ml", 34, 32, 36),
        ("Tata Salt 1kg", 28, 26, 30),
        ("Aashirvaad Atta 5kg", 265, 259, 290),
        ("Fortune Oil 1L", 145, 149, 160),
        ("Maggi 70g", 14, 15, 15),
    ]
    for name, b_price, z_price, mrp in compare_data:
        cp = models.CompareProduct(name=name, image_url=IMG + name.split()[0])
        db.add(cp)
        db.flush()
        db.add(models.ProductPrice(product_id=cp.id, platform_id=blinkit.id,
                                   price=b_price, mrp=mrp, available=True, source="seed"))
        db.add(models.ProductPrice(product_id=cp.id, platform_id=zepto.id,
                                   price=z_price, mrp=mrp, available=True, source="seed"))
    db.commit()
