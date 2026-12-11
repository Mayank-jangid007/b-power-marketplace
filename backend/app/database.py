# Database connection setup
# DATABASE_URL set hai to PostgreSQL, nahi to SQLite (local run easy)
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./app.db"
# Render/Supabase "postgres://" dete hain; hum psycopg2 driver use karte hain,
# isliye URL ko "postgresql+psycopg2://" banana padta hai
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

# SQLite ko ek extra setting chahiye hoti hai
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
# pool_pre_ping: band ho chuka connection pehle check karke naya banao (hang fix)
engine = create_engine(DATABASE_URL, connect_args=connect_args,
                       pool_pre_ping=True, pool_recycle=280)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    # Har request ko ek DB session do, kaam khatam to band karo
    # FastAPI me ise "dependency injection" kehte hain (Express ke middleware jaisa)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
