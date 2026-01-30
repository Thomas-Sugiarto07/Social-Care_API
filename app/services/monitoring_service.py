from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, date, timedelta
from app.models.user import User
from app.models.checkin import CheckIn
from app.models.escalation_rule import EscalationRule
from app.services.notification_service import create_notification, notify_emergency_contacts
from app.models.notification import NotificationType
from app.core.config import settings


async def check_missed_checkins(db: Session):
    """
    Background task to check for missed check-ins and trigger escalations
    """
    today = date.today()
    
    # Get active escalation rule
    rule = db.query(EscalationRule).filter(
        EscalationRule.is_active == True
    ).first()
    
    if not rule:
        # Use default settings
        max_delay_hours = settings.MAX_CHECKIN_DELAY_HOURS
        max_missed_days = settings.MAX_MISSED_DAYS
    else:
        max_delay_hours = rule.max_delay_hours
        max_missed_days = rule.max_missed_days
    
    # Get users who are living alone and active
    users = db.query(User).filter(
        User.is_living_alone == True,
        User.is_active == True
    ).all()
    
    for user in users:
        # Get last check-in
        last_checkin = db.query(CheckIn).filter(
            CheckIn.user_id == user.id
        ).order_by(CheckIn.checkin_date.desc()).first()
        
        if not last_checkin:
            continue
        
        last_checkin_date = last_checkin.checkin_date
        hours_since_checkin = (datetime.utcnow() - last_checkin_date).total_seconds() / 3600
        days_since_checkin = (today - last_checkin_date.date()).days
        
        # Check if check-in is late (within same day but past preferred time)
        if hours_since_checkin > max_delay_hours and days_since_checkin == 0:
            # Send reminder
            create_notification(
                db,
                user.id,
                NotificationType.REMINDER,
                "Check-in Reminder",
                f"You haven't checked in today. Please check in to let us know you're okay."
            )
        
        # Check if check-in is missed (1 day)
        elif days_since_checkin == 1:
            # Send warning
            create_notification(
                db,
                user.id,
                NotificationType.WARNING,
                "Missed Check-in Warning",
                f"You missed your check-in yesterday. Please check in as soon as possible."
            )
        
        # Check if multiple days missed - escalate to emergency contacts
        elif days_since_checkin >= max_missed_days:
            # Create emergency notification
            create_notification(
                db,
                user.id,
                NotificationType.EMERGENCY,
                "Emergency: Multiple Missed Check-ins",
                f"You have missed check-ins for {days_since_checkin} days. Emergency contacts have been notified."
            )
            
            # Notify emergency contacts
            await notify_emergency_contacts(
                db,
                user.id,
                f"ALERT: {user.full_name} has not checked in for {days_since_checkin} days. Please check on them immediately."
            )


def get_monitoring_status(db: Session, user_id: int) -> str:
    """
    Get current monitoring status for a user
    Returns: NORMAL, LATE, or MISSED
    """
    today = date.today()
    
    last_checkin = db.query(CheckIn).filter(
        CheckIn.user_id == user_id
    ).order_by(CheckIn.checkin_date.desc()).first()
    
    if not last_checkin:
        return "MISSED"
    
    last_checkin_date = last_checkin.checkin_date
    hours_since_checkin = (datetime.utcnow() - last_checkin_date).total_seconds() / 3600
    days_since_checkin = (today - last_checkin_date.date()).days
    
    if days_since_checkin == 0:
        return "NORMAL"
    elif days_since_checkin == 1 or hours_since_checkin > settings.MAX_CHECKIN_DELAY_HOURS:
        return "LATE"
    else:
        return "MISSED"