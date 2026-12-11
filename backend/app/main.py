# App ka entry point: saare routers yahan judte hain
# Chalane ke liye: uvicorn app.main:app --reload --port 8000
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine, SessionLocal
from . import models  # noqa: tables register karne ke liye
from .seed import seed
from .routers import (auth_routes, compare_routes, product_routes,
                      order_routes, vendor_routes, admin_routes)

app = FastAPI(title="B-Power Quick-Commerce Aggregator & Marketplace")

# Frontend (localhost:3000) ko backend se baat karne do
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
def startup():
    # Tables banao + demo data bharo (pehli baar)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Har feature ka alag router (clean architecture)
app.include_router(auth_routes.router)
app.include_router(compare_routes.router)
app.include_router(product_routes.router)
app.include_router(order_routes.router)
app.include_router(vendor_routes.router)
app.include_router(admin_routes.router)
