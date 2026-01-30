from sqlalchemy.orm import Session
from app.models.notification import Notification, NotificationType
from app.models.emergency_contact import EmergencyContact
import httpx
from app.core.config import settings


def create_notification(
    db: Session,
    user_id: int,
    notification_type: NotificationType,
    title: str,
    message: str
):
    notification = Notification(
        user_id=user_id,
        type=notification_type,
        title=title,
        message=message
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


async def send_webhook_notification(data: dict):
    if settings.WEBHOOK_URL:
        try:
            async with httpx.AsyncClient() as client:
                await client.post(settings.WEBHOOK_URL, json=data, timeout=10.0)
        except Exception as e:
            print(f"Webhook notification failed: {e}")


async def notify_emergency_contacts(db: Session, user_id: int, message: str):
    contacts = db.query(EmergencyContact).filter(
        EmergencyContact.user_id == user_id,
        EmergencyContact.is_active == True
    ).order_by(EmergencyContact.priority).all()
    
    for contact in contacts:
        # Send notification via webhook or email gateway
        notification_data = {
            "contact_name": contact.name,
            "contact_phone": contact.phone,
            "contact_email": contact.email,
            "message": message,
            "priority": contact.priority
        }
        await send_webhook_notification(notification_data)