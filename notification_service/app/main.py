from fastapi import FastAPI, BackgroundTasks, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
import uuid
from typing import List

from .models import *
from .email_sender import email_sender
from .storage import templates_db, notifications_db

app = FastAPI(
    title="Notification Service",
    description="Microservice for sending email notifications",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post(
    "/notify/email",
    response_model=NotificationResponse,
    status_code=status.HTTP_202_ACCEPTED
)
async def notify_email(
    request: EmailNotificationRequest,
    background_tasks: BackgroundTasks
):
    notification_id = str(uuid.uuid4())
    
    # Store notification status
    notifications_db[notification_id] = NotificationStatus.QUEUED
    
    # Add background task
    background_tasks.add_task(
        process_email_notification,
        notification_id,
        request
    )
    
    return NotificationResponse(
        notification_id=notification_id,
        status=NotificationStatus.QUEUED
    )

@app.get("/status/{notification_id}", response_model=NotificationResponse)
async def get_status(notification_id: str):
    if notification_id not in notifications_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    return NotificationResponse(
        notification_id=notification_id,
        status=notifications_db[notification_id]
    )

@app.get("/templates", response_model=List[EmailTemplate])
async def get_templates():
    return list(templates_db.values())

@app.post("/templates", status_code=status.HTTP_201_CREATED)
async def create_template(template: EmailTemplate):
    templates_db[template.key] = template
    return {"message": f"Template '{template.key}' created successfully"}

@app.put("/templates/{template_key}")
async def update_template(template_key: str, template: EmailTemplate):
    if template_key not in templates_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{template_key}' not found"
        )
    
    templates_db[template_key] = template
    return {"message": f"Template '{template_key}' updated successfully"}

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy")

async def process_email_notification(
    notification_id: str,
    request: EmailNotificationRequest
):
    """Background task to process email notification"""
    try:
        await email_sender.send_email(request)
        notifications_db[notification_id] = NotificationStatus.SENT
    except Exception as e:
        notifications_db[notification_id] = NotificationStatus.FAILED
        # In production, log the error properly
        print(f"Failed to send email: {str(e)}")