from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import db
import datetime

router = APIRouter()

@router.get("/")
def health_check(db_session: Session = Depends(db.get_session)):
    """
    Проверка здоровья сервиса и подключения к БД.
    """
    try:
        # Проверяем подключение к БД
        db_session.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "connected",
            #"timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "error": str(e),
            #"timestamp": datetime.utcnow().isoformat()
        }