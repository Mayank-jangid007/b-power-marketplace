# Database tables (Task 3 ke saare entities yahan hain)
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    # Login karne wala har banda: customer / vendor / admin
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="customer")  # customer | vendor | admin
    created_at = Column(DateTime, default=now)


class Vendor(Base):
    # Seller ki dukaan ki detail, user se judi hui
    __tablename__ = "vendors"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    shop_name = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending | approved | rejected
    user = relationship("User")
    products = relationship("Product", back_populates="vendor")


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)


class Product(Base):
    # Marketplace ka product, kisi ek vendor ka hota hai
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, default="")
    image_url = Column(String, default="")
    price = Column(Float, nullable=False)
    mrp = Column(Float, default=0)  # discount dikhane ke liye
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    vendor = relationship("Vendor", back_populates="products")
    category = relationship("Category")
    inventory = relationship("Inventory", uselist=False, back_populates="product")


class Inventory(Base):
    # Stock kitna bacha hai, product se alag table me
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True)
    stock = Column(Integer, default=0)
    product = relationship("Product", back_populates="inventory")


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("users.id"))
    total = Column(Float, default=0)
    status = Column(String, default="placed")  # placed | shipped | delivered | cancelled
    created_at = Column(DateTime, default=now)
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    # Ek order ke andar ki har line (kaunsa product, kitna, kis vendor ka)
    # vendor_id yahan hai isliye order vendor-wise split ho sakta hai (bonus)
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    qty = Column(Integer, default=1)
    price = Column(Float, nullable=False)
    status = Column(String, default="placed")
    order = relationship("Order", back_populates="items")
    product = relationship("Product")


class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    amount = Column(Float, nullable=False)
    method = Column(String, default="cod")  # cod | upi | card (demo)
    status = Column(String, default="pending")


class Commission(Base):
    # Platform ka hissa: har vendor sale par 10% commission (bonus)
    __tablename__ = "commissions"
    id = Column(Integer, primary_key=True)
    order_item_id = Column(Integer, ForeignKey("order_items.id"))
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    amount = Column(Float, nullable=False)
    rate = Column(Float, default=0.10)


class Platform(Base):
    # Quick-commerce platform: Blinkit, Zepto
    __tablename__ = "platforms"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)


class CompareProduct(Base):
    # Price comparison wala grocery product (marketplace product se alag)
    __tablename__ = "compare_products"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    image_url = Column(String, default="")
    prices = relationship("ProductPrice", back_populates="product")


class ProductPrice(Base):
    # Ek product ki ek platform par price + discount + availability
    __tablename__ = "product_prices"
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("compare_products.id"))
    platform_id = Column(Integer, ForeignKey("platforms.id"))
    price = Column(Float, nullable=False)
    mrp = Column(Float, default=0)
    available = Column(Boolean, default=True)
    source = Column(String, default="seed")  # seed | live (scraper)
    updated_at = Column(DateTime, default=now, onupdate=now)
    product = relationship("CompareProduct", back_populates="prices")
    platform = relationship("Platform")
