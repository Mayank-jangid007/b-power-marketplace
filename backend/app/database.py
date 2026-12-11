# Database connection setup
# DATABASE_URL set hai to PostgreSQL, nahi to SQLite (local run easy)
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./app.db"
# Render/Supabase "postgres://" dete hain, SQLAlchemy ko "postgresql://" chahiye
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# SQLite ko ek extra setting chahiye hoti hai
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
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
