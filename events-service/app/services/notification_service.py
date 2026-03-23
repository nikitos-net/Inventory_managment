import httpx
from typing import Optional, Dict, Any
from app.settings import settings

class NotificationService:
    def __init__(self):
        self.base_url = settings.NOTIFICATION_SERVICE_URL
    
    async def send_notification(
        self, 
        to_email: str, 
        template_key: str, 
        payload: Dict[str, Any]
    ) -> bool:
        """
        Отправка уведомления через микросервис
        Возвращает True если успешно, False если ошибка
        """
        try:
            # Проверяем доступность микросервиса
            try:
                health_response = httpx.get(f"{self.base_url}/health", timeout=2.0)
                if health_response.status_code != 200:
                    return False
            except:
                return False
            
            # Отправляем уведомление
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(
                    f"{self.base_url}/notify/email",
                    json={
                        "to_email": to_email,
                        "template_key": template_key,
                        "payload": payload
                    }
                )
                
                return response.status_code == 202
                
        except Exception:
            return False
    
    def get_template_key(self, event_type: str) -> str:
        """
        Определение шаблона по типу события
        """
        template_mapping = {
            "user_registered": "welcome",
            "order_created": "order_confirmation", 
            "password_reset": "password_reset",
            "payment_received": "payment_confirmation"
        }
        return template_mapping.get(event_type, "default")

notification_service = NotificationService()