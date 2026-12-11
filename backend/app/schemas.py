# Request/response ka shape + validation
# FastAPI me Pydantic ye kaam karta hai (Express me zod/joi jaisa)
from pydantic import BaseModel, Field
from typing import Optional, List


class RegisterIn(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=6)
    role: str = "customer"  # customer | vendor
    shop_name: Optional[str] = None  # vendor ke liye


class LoginIn(BaseModel):
    email: str
    password: str


class ProductIn(BaseModel):
    name: str = Field(min_length=2)
    description: str = ""
    image_url: str = ""
    price: float = Field(gt=0)
    mrp: float = Field(default=0, ge=0)
    category_id: int
    stock: int = Field(default=0, ge=0)


class CategoryIn(BaseModel):
    name: str = Field(min_length=2)


class CartItemIn(BaseModel):
    product_id: int
    qty: int = Field(gt=0)


class CheckoutIn(BaseModel):
    items: List[CartItemIn] = Field(min_length=1)  # khali cart par order nahi
    payment_method: str = "cod"


class StatusIn(BaseModel):
    status: str  # placed | shipped | delivered | cancelled
