from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.auth.security import verify_token
from app.database import db
from app.models.user import User

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db_session: Session = Depends(db.get_session)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token_data = verify_token(credentials.credentials)
        user = db_session.query(User).filter(User.id == token_data.user_id).first()
        if user is None:
            raise credentials_exception
        return user
    except Exception:
        raise credentials_exception

def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role not in ["user", "admin"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Ролевые зависимости
def require_admin(current_user: User = Depends(get_current_active_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

def require_user_or_admin(current_user: User = Depends(get_current_active_user)) -> User:
    # Все активные пользователи (user и admin) имеют доступ
    return current_user