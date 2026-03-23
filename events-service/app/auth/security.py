import jwt
from datetime import datetime, timedelta
from typing import Optional
from app.schemas.auth import TokenData
from app.settings import settings

def create_access_token(data: dict):
    to_encode = data.copy()
    to_encode["sub"] = str(to_encode["sub"])
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
    return encoded_jwt

def verify_token(token: str) -> TokenData:

    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    user_id: int = payload.get("sub")
    email: str = payload.get("email")
    role: str = payload.get("role")
            
    return TokenData(user_id=user_id, email=email, role=role)