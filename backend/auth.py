import os
from typing import Optional
from fastapi import Depends, HTTPException, Request
from jose import jwt, JWTError
from sqlmodel import Session
from db import get_session
import models

JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGO = os.getenv("JWT_ALGO", "HS256")


def create_jwt(payload: dict) -> str:
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)


def verify_jwt(token: str) -> dict:
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
        return data
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_token_from_request(request: Request) -> Optional[str]:
    # prefer cookie token
    token = request.cookies.get("erp_token")
    if token:
        return token
    # fallback to Authorization header
    auth = request.headers.get("Authorization")
    if auth and auth.lower().startswith("bearer "):
        return auth.split(" ", 1)[1]
    return None


def get_current_user(request: Request, session: Session = Depends(get_session)) -> models.User:
    token = get_token_from_request(request)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    data = verify_jwt(token)
    sub = data.get("sub")
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    user = session.get(models.User, int(sub))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def require_admin(user: models.User = Depends(get_current_user)) -> models.User:
    if not getattr(user, "is_admin", False):
        raise HTTPException(status_code=403, detail="Admin role required")
    return user
