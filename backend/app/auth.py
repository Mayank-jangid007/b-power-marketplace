# Login security: password hash + JWT token
# Express me jsonwebtoken + bcrypt hota hai, yahan Python ke built-in tools use kiye
import os, json, hmac, hashlib, base64, time, secrets
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from .database import get_db
from . import models

SECRET = os.getenv("JWT_SECRET", "change-me-in-production")


# Render free tier CPU bahut slow hai: 100k rounds par login 10-90s lag raha tha.
# 20k rounds demo ke liye safe + fast hai; count hash me save hota hai taaki
# purane hash bhi verify ho jayein aur baad me count badhaya ja sake.
ITERATIONS = 20_000


def hash_password(password: str) -> str:
    # Password ko seedha save nahi karte, salt ke sath hash karte hain
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), ITERATIONS)
    return f"{ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    parts = stored.split("$")
    if len(parts) == 3:  # naya format: iterations$salt$digest
        iterations, salt, digest = int(parts[0]), parts[1], parts[2]
    else:  # purana format: salt$digest (100k rounds)
        iterations, salt, digest = 100_000, parts[0], parts[1]
    check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    return hmac.compare_digest(check.hex(), digest)


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def create_token(user: models.User) -> str:
    # JWT = header.payload.signature, payload me user id + role
    header = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = _b64(json.dumps({
        "sub": user.id, "role": user.role, "exp": int(time.time()) + 86400
    }).encode())
    signature = _b64(hmac.new(SECRET.encode(), f"{header}.{payload}".encode(), hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"


def decode_token(token: str) -> dict:
    try:
        header, payload, signature = token.split(".")
        expected = _b64(hmac.new(SECRET.encode(), f"{header}.{payload}".encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            raise ValueError
        data = json.loads(base64.urlsafe_b64decode(payload + "=="))
        if data["exp"] < time.time():
            raise ValueError
        return data
    except Exception:
        raise HTTPException(401, "Invalid or expired token")


def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)):
    # Har protected route se pehle ye chalta hai (Express auth middleware jaisa)
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Login required")
    data = decode_token(authorization[7:])
    user = db.get(models.User, data["sub"])
    if not user:
        raise HTTPException(401, "User not found")
    return user


def require_role(*roles):
    # Role check: sirf allowed role wale hi aage badhenge
    def checker(user=Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(403, f"Only {', '.join(roles)} can do this")
        return user
    return checker
