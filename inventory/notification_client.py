import httpx
from django.conf import settings

class NotificationClient:
    def __init__(self):
        self.base_url = getattr(settings, 'NOTIFICATION_SERVICE_URL', 'http://localhost:8001')
        print(f"🔧 Notification client initialized with URL: {self.base_url}")
    
    def send_notification(self, to_email: str, template_key: str, payload: dict):
        """Send notification to microservice - SAFE VERSION"""
        try:
            print(f"🔄 Attempting to send notification to {to_email}")
            
            # Проверяем, доступен ли микросервис
            try:
                health_response = httpx.get(f"{self.base_url}/health", timeout=2.0)
                if health_response.status_code != 200:
                    print(f"⚠️ Microservice health check failed: {health_response.status_code}")
                    return False
            except:
                print(f"⚠️ Microservice is not available at {self.base_url}")
                return False
            
            # Отправляем уведомление
            response = httpx.post(
                f"{self.base_url}/notify/email",
                json={
                    "to_email": to_email,
                    "template_key": template_key,
                    "payload": payload
                },
                timeout=5.0
            )
            
            if response.status_code == 202:
                print(f"✅ Notification sent successfully to {to_email}")
                return True
            else:
                print(f"⚠️ Notification failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Notification service error: {e}")
            # ВАЖНО: Не падаем, просто возвращаем False
            return False

notification_client = NotificationClient()