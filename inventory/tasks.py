from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import User
import requests
import time
 
@shared_task
def send_telegram_message(user_id):
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
        return
    time.sleep(5)
    user = User.objects.get(id=user_id)
    message = f"Пользователь {user.username} зарегистрировался!"
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': settings.TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    }
        
    response = requests.post(url, json=payload)
    response.raise_for_status()