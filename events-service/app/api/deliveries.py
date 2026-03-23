from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.models.delivery import Delivery
from app.models.event import Event
from app.schemas.delivery import DeliveryOut
from app.auth.dependencies import require_admin
from app.database import db

router = APIRouter()

@router.get("/", response_model=List[DeliveryOut], summary="Получить список доставок")
def get_deliveries(
    page: int = Query(0, ge=0, description="Номер страницы (начинается с 0)"),
    page_size: int = Query(10, ge=1, le=100, description="Размер страницы (1-100)"),
    status: Optional[str] = Query(None, description="Фильтр по статусу (queued/sent/failed)"),
    channel: Optional[str] = Query(None, description="Фильтр по каналу (websocket/email)"),
    event_type: Optional[str] = Query(None, description="Фильтр по типу события"),
    db_session: Session = Depends(db.get_session),
    current_user = Depends(require_admin)
):
    """
    Получение списка доставок. Доступно только для admin.
    
    - **page**: номер страницы (начинается с 0)
    - **page_size**: количество записей на странице (1-100)
    - **status**: фильтр по статусу (опционально)
    - **channel**: фильтр по каналу (опционально)
    - **event_type**: фильтр по типу события (опционально)
    """
    try:
        # Вычисляем смещение для пагинации
        skip = page * page_size
        
        # Базовый запрос с join к events
        query = db_session.query(Delivery).join(Event)
        
        # Применяем фильтры
        if status:
            query = query.filter(Delivery.status == status)
        if channel:
            query = query.filter(Delivery.channel == channel)
        if event_type:
            query = query.filter(Event.type == event_type)
        
        # Выполняем запрос с пагинацией
        deliveries = query.order_by(Delivery.created_at.desc()).offset(skip).limit(page_size).all()
        
        return deliveries
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка при получении доставок: {str(e)}"
        )