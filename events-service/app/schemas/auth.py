from pydantic import BaseModel, EmailStr
from typing import Optional

class TokenRequest(BaseModel):
    email: EmailStr
    role: str = "user"

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    role: str

class TokenData(BaseModel):
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None