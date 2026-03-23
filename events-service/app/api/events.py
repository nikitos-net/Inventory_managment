from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.tasks.notification_tasks import process_email_delivery
from app.models.event import Event
from app.models.user import User
from app.models.delivery import Delivery
from app.schemas.event import EventIn, EventOut, EventResponse
from app.auth.dependencies import require_user_or_admin
from app.database import db
from app.settings import settings
from app.services.websocket_delivery_service import websocket_delivery_service

router = APIRouter()

@router.post("/", response_model=EventResponse, summary="Создать новое событие")
async def create_event(
    event: EventIn,
    background_tasks: BackgroundTasks,
    db_session: Session = Depends(db.get_session),
    current_user: User = Depends(require_user_or_admin),
):
    """
    Создание нового события в системе и связанных доставок.
    
    - **type**: тип события (например, "user_registered", "order_created")
    - **user_id**: идентификатор пользователя
    - **payload**: произвольные данные события в формате JSON
    """
    try:
        # Проверяем права доступа
        if current_user.role == "user" and event.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can only create events for yourself"
            )
        
        # Проверим существование пользователя
        user = db_session.query(User).filter(User.id == event.user_id).first()
        if not user:
            raise HTTPException(
                status_code=404, 
                detail=f"Пользователь с ID {event.user_id} не найден"
            )
        
        # Создаем событие
        db_event = Event(
            type=event.type,
            user_id=event.user_id,
            payload=event.payload
        )
        
        db_session.add(db_event)
        db_session.flush()  # Получаем ID события без коммита
        
        # Создаем доставки для разных каналов
        delivery_ids = []
        channels = ["websocket"]
        if event.type in settings.EMAIL_EVENT_TYPES:
            channels.append("email")
        
        for channel in channels:
            delivery = Delivery(
                event_id=db_event.id,
                channel=channel,
                status="queued",
                meta={"auto_created": True}
            )
            db_session.add(delivery)
            db_session.flush()
            delivery_ids.append(delivery.id)
            
            # Запускаем фоновую задачу для email доставок
            if channel == "email":
                background_tasks.add_task(
                    process_email_delivery,
                    delivery_id=delivery.id
                )
            elif channel == "websocket":
                # Send WebSocket notification immediately
                event_data = {
                    "id": db_event.id,
                    "type": db_event.type,
                    "payload": db_event.payload,
                    "created_at": db_event.created_at.isoformat()
                }
                background_tasks.add_task(
                    websocket_delivery_service.send_websocket_notification,
                    event_data=event_data,
                    user_id=event.user_id,
                    delivery_id=delivery.id
                )
        
        db_session.commit()
        
        return EventResponse(
            event_id=db_event.id,
            delivery_ids=delivery_ids
        )
        
    except HTTPException:
        db_session.rollback()
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка при создании события: {str(e)}")

@router.get("/", response_model=List[EventOut], summary="Получить список событий")
def get_events(
    page: int = Query(0, ge=0, description="Номер страницы (начинается с 0)"),
    page_size: int = Query(10, ge=1, le=100, description="Размер страницы (1-100)"),
    type: Optional[str] = Query(None, description="Фильтр по типу события"),
    date_from: Optional[datetime] = Query(None, description="Фильтр от даты (created_at >= date_from)"),
    date_to: Optional[datetime] = Query(None, description="Фильтр до даты (created_at <= date_to)"),
    db_session: Session = Depends(db.get_session),
    current_user: User = Depends(require_user_or_admin)
):
    """
    Получение списка событий с возможностью фильтрации.
    
    - **page**: номер страницы (начинается с 0)
    - **page_size**: количество записей на странице (1-100)
    - **type**: фильтр по типу события (опционально)
    - **date_from**: фильтр от даты (опционально)
    - **date_to**: фильтр до даты (опционально)
    """
    try:
        # Вычисляем смещение для пагинации
        skip = page * page_size
        
        # Базовый запрос
        query = db_session.query(Event)

        # Ограничение по пользователю
        if current_user.role == "user":
            query = query.filter(Event.user_id == current_user.id)
        
        # Применяем фильтры
        if type:
            query = query.filter(Event.type == type)
        if date_from:
            query = query.filter(Event.created_at >= date_from)
        if date_to:
            query = query.filter(Event.created_at <= date_to)
        
        # Выполняем запрос с пагинацией
        events = query.order_by(Event.created_at.desc()).offset(skip).limit(page_size).all()
        
        return events
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка при получении событий: {str(e)}"
        )

@router.get("/{event_id}", response_model=EventOut, summary="Получить событие по ID")
def get_event(
    event_id: int, 
    db_session: Session = Depends(db.get_session),
    current_user: User = Depends(require_user_or_admin)
):
    """
    Получение конкретного события по его ID.
    
    - **event_id**: ID события
    """
    try:
        event = db_session.query(Event).filter(Event.id == event_id).first()
        
        if event is None:
            raise HTTPException(
                status_code=404,
                detail="Событие не найдено"
            )
        
        # Проверяем права доступа
        if current_user.role == "user" and event.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )
            
        return event
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка при получении события: {str(e)}"
        )