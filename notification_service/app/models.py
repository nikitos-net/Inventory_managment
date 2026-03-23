from pydantic import BaseModel, EmailStr
from typing import Dict, Optional, List
from enum import Enum

class NotificationStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    FAILED = "failed"

class EmailNotificationRequest(BaseModel):
    to_email: EmailStr
    template_key: str
    payload: Dict[str, str]

class EmailTemplate(BaseModel):
    key: str
    subject: str
    body: str

class NotificationResponse(BaseModel):
    notification_id: str
    status: NotificationStatus
    error_message: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    service: str = "notification-service"