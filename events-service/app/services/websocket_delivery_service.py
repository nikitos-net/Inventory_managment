from app.services.websocket_manager import websocket_manager
from app.database import db
from app.models.delivery import Delivery
from datetime import datetime

class WebSocketDeliveryService:
    async def send_websocket_notification(self, event_data: dict, user_id: int, delivery_id: int = None):
        """
        Send WebSocket notification and update delivery status
        """
        db_session = db.get_session()
        try:
            # Prepare message
            message = {
                "type": "event_created",
                "event_id": event_data["id"],
                "event_type": event_data["type"],
                "payload": event_data["payload"],
                "created_at": event_data["created_at"],
            }
            
            # Send to specific user
            await websocket_manager.send_personal_message(message, user_id)
            
            # Update delivery status if delivery_id provided
            if delivery_id:
                delivery = db_session.query(Delivery).filter(Delivery.id == delivery_id).first()
                if delivery:
                    delivery.status = "sent"
                    delivery.meta = {
                        "sent_at": datetime.utcnow().isoformat(),
                        "recipients": [user_id]
                    }
                    db_session.commit()
            
            return True
            
        except Exception as e:
            # Update delivery status to failed
            if delivery_id:
                try:
                    delivery = db_session.query(Delivery).filter(Delivery.id == delivery_id).first()
                    if delivery:
                        delivery.status = "failed"
                        delivery.meta = {
                            "error": str(e),
                            "failed_at": datetime.utcnow().isoformat()
                        }
                        db_session.commit()
                except:
                    pass
            return False
        finally:
            db_session.close()

websocket_delivery_service = WebSocketDeliveryService()