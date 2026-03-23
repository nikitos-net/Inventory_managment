from .models import NotificationStatus, EmailTemplate
from typing import Dict

# In-memory storage (replace with database in production)
templates_db: Dict[str, EmailTemplate] = {}
notifications_db: Dict[str, NotificationStatus] = {}

# Default templates
def initialize_default_templates():
    templates_db.update({
        "welcome": EmailTemplate(
            key="welcome",
            subject="Добро пожаловать в Business Inventory, {{username}}!",
            body="""
            <h1>Добро пожаловать в Business Inventory!</h1>
            <p>Уважаемый(ая) <strong>{{username}}</strong>,</p>
            <p>Спасибо за регистрацию в нашей системе управления инвентарем.</p>
            <p>Теперь вы можете:</p>
            <ul>
                <li>Просматривать текущие остатки товаров</li>
                <li>Создавать движения инвентаря</li>
                <li>Отслеживать историю операций</li>
            </ul>
            <p>Если у вас возникнут вопросы, обратитесь в службу поддержки.</p>
            <br>
            <p>С уважением,<br>Команда Business Inventory</p>
            """
        ),
        "order_created": EmailTemplate(
            key="order_created",
            subject="Создан новый заказ #{{order_id}}",
            body="""
            <h1>Новый заказ создан</h1>
            <p>Номер заказа: <strong>#{{order_id}}</strong></p>
            <p>Статус: {{status}}</p>
            <p>Дата создания: {{created_at}}</p>
            <br>
            <p>Подробности заказа доступны в вашем личном кабинете.</p>
            """
        ),
        "password_reset": EmailTemplate(
            key="password_reset",
            subject="Восстановление пароля - Business Inventory",
            body="""
            <h1>Восстановление пароля</h1>
            <p>Для восстановления пароля перейдите по ссылке:</p>
            <p><a href="{{reset_link}}">Восстановить пароль</a></p>
            <p>Ссылка действительна в течение 24 часов.</p>
            <br>
            <p>Если вы не запрашивали восстановление пароля, проигнорируйте это письмо.</p>
            """
        )
    })

initialize_default_templates()