import requests
from django.conf import settings


class FastAPIClient:
    def __init__(self):
        self.base_url = getattr(settings, 'FASTAPI_SERVICE_URL', 'http://localhost:8880')
    
    def _get_or_create_user(self, mail, role):
        """
        Создает или получает пользователя в FastAPI и возвращает JWT токен
        """
        try:
            # Пытаемся получить токен для пользователя
            response = requests.post(
                f'{self.base_url}/auth/token',
                json={
                    "email": mail,
                    "role": role
                },
            )
            
            if response.status_code == 200:
                token_data = response.json()
                return token_data
            else:
                return None
                
        except:
            return None
    
    def send_event(self, mail: str, role: str, event_type: str, user_payload: dict):
        """
        Отправляет событие в FastAPI от имени пользователя user@example.com
        """
        try:
            # Получаем JWT токен
            token_data = self._get_or_create_user(mail, role)
            token = token_data["access_token"]
            user_id = token_data["user_id"]
            if not token:
                return False
            
            # Отправляем событие
            response = requests.post(
                f'{self.base_url}/events',
                json={
                    "type": event_type,
                    "user_id": user_id,  # ID пользователя user@example.com в FastAPI
                    "payload": user_payload
                },
                headers={'Authorization': f'Bearer {token}'},
            )
            
            if response.status_code == 200:
                return True
            else:
                return False
                
        except:
            return False

fastapi_client = FastAPIClient()