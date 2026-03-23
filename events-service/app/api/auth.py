from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import TokenRequest, TokenResponse
from app.auth.security import create_access_token
from app.database import db

router = APIRouter()

@router.post("/token", response_model=TokenResponse, summary="Получить токен")
def get_token(
    token_request: TokenRequest,
    db_session: Session = Depends(db.get_session)
):
    """
    Получение JWT токена аутентификации.
    
    - **email**: email пользователя
    - **role**: роль пользователя (user/admin)
    """
    try:
        # Ищем пользователя в базе
        user = db_session.query(User).filter(User.email == token_request.email).first()
        
        # Если пользователь не найден - создаем нового
        if not user:
            user = User(
                email=token_request.email,
                role=token_request.role
            )
            db_session.add(user)
            db_session.commit()
            db_session.refresh(user)
        
        # Создаем JWT токен
        access_token = create_access_token(
            data={
                "sub": user.id,
                "email": user.email,
                "role": user.role
            }
        )
        
        return TokenResponse(
            access_token=access_token,
            user_id=user.id,
            email=user.email,
            role=user.role
        )
        
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка при создании/поиске пользователя: {str(e)}"
        )

@router.post("/verify-token")
def verify_token_debug(token: str):
    """
    Эндпоинт для отладки проверки токена
    """
    try:
        from app.auth.security import verify_token
        token_data = verify_token(token)
        return {
            "valid": True,
            "user_id": token_data.user_id,
            "email": token_data.email,
            "role": token_data.role
        }
    except Exception as e:
        return {
            "valid": False,
            "error": str(e)
        }