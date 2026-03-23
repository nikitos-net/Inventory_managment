import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from .config import settings
from .models import EmailNotificationRequest
from .storage import templates_db
from .templates import TemplateRenderer

class EmailSender:
    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password
        self.from_email = settings.from_email

    async def send_email(self, request: EmailNotificationRequest) -> None:
        """Send email using SMTP"""
        template = templates_db.get(request.template_key)
        if not template:
            raise ValueError(f"Template '{request.template_key}' not found")

        # Render template
        subject, body = TemplateRenderer.render_template(template, request.payload)

        # Create message
        message = MIMEMultipart()
        message['From'] = self.from_email
        message['To'] = request.to_email
        message['Subject'] = subject
        message.attach(MIMEText(body, 'html'))

        # Send email
        try:
            # Для MailHog не требуется аутентификация
            if self.smtp_host == 'localhost' and self.smtp_port == 1025:
                # Локальная отправка без TLS
                await aiosmtplib.send(
                    message,
                    hostname=self.smtp_host,
                    port=self.smtp_port,
                    use_tls=False
                )
            else:
                # Продакшен отправка с TLS
                await aiosmtplib.send(
                    message,
                    hostname=self.smtp_host,
                    port=self.smtp_port,
                    username=self.smtp_user,
                    password=self.smtp_password,
                    use_tls=True
                )
                
            print(f"✅ Email sent to {request.to_email}")
            
        except Exception as e:
            raise Exception(f"Failed to send email: {str(e)}")

email_sender = EmailSender()