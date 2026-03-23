from app.services.notification_service import notification_service
from app.database import db
from app.models.delivery import Delivery
from app.models.event import Event
from app.models.user import User
from datetime import datetime

async def process_email_delivery(delivery_id: int):
    """
    Фоновая задача для обработки email-доставки
    """
    db_session = db.get_session()
    try:
        # Получаем доставку и связанные данные
        delivery = db_session.query(Delivery).filter(Delivery.id == delivery_id).first()
        if not delivery:
            return
        
        event = db_session.query(Event).filter(Event.id == delivery.event_id).first()
        user = db_session.query(User).filter(User.id == event.user_id).first()
        
        if not event or not user:
            delivery.status = "failed"
            delivery.meta = {"error": "Event or user not found"}
            db_session.commit()
            return
        
        # Отправляем уведомление
        template_key = notification_service.get_template_key(event.type)
        success = await notification_service.send_notification(
            to_email=user.email,
            template_key=template_key,
            payload=event.payload
        )
        
        # Обновляем статус доставки
        if success:
            delivery.status = "sent"
            delivery.meta = {
                "sent_at": datetime.utcnow().isoformat(),
                "mail": user.email,
                "template_key": template_key
            }
        else:
            delivery.status = "failed"
            delivery.meta = {
                "error": "Notification service unavailable",
                "failed_at": datetime.utcnow().isoformat()
            }
        
        db_session.commit()
        
    except Exception as e:
        # В случае ошибки отмечаем доставку как failed
        try:
            delivery.status = "failed"
            delivery.meta = {"error": str(e)}
            db_session.commit()
        except:
            pass
    finally:
        db_session.close()