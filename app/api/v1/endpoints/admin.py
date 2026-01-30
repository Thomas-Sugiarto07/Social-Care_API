from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, date, timedelta
from app.db.database import get_db
from app.models.user import User
from app.models.checkin import CheckIn
from app.api.deps import get_current_active_user, require_role
from app.services.audit_service import log_audit
from app.services.notification_service import create_notification
from app.models.notification import NotificationType

router = APIRouter()


@router.get("/users")
def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/users/{user_id}/activity")
def get_user_activity(
    user_id: int,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    start_date = date.today() - timedelta(days=days)
    
    checkins = db.query(CheckIn).filter(
        and_(
            CheckIn.user_id == user_id,
            CheckIn.checkin_date >= start_date
        )
    ).order_by(CheckIn.checkin_date.desc()).all()
    
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "is_living_alone": user.is_living_alone
        },
        "checkins": checkins,
        "total_checkins": len(checkins)
    }


@router.get("/missed-checkins")
def get_missed_checkins(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    # Get users who are living alone
    living_alone_users = db.query(User).filter(
        User.is_living_alone == True,
        User.is_active == True
    ).all()
    
    missed_users = []
    for user in living_alone_users:
        # Check if they checked in today or yesterday
        recent_checkin = db.query(CheckIn).filter(
            and_(
                CheckIn.user_id == user.id,
                func.date(CheckIn.checkin_date) >= yesterday
            )
        ).first()
        
        if not recent_checkin:
            # Calculate days missed
            last_checkin = db.query(CheckIn).filter(
                CheckIn.user_id == user.id
            ).order_by(CheckIn.checkin_date.desc()).first()
            
            days_missed = 0
            if last_checkin:
                days_missed = (today - last_checkin.checkin_date.date()).days
            
            missed_users.append({
                "user_id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "last_checkin": last_checkin.checkin_date if last_checkin else None,
                "days_missed": days_missed
            })
    
    return {
        "total_missed": len(missed_users),
        "users": missed_users
    }


@router.post("/users/{user_id}/suspend")
def suspend_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = False
    db.commit()
    
    log_audit(db, current_user.id, "suspend_user", "admin", {
        "target_user_id": user_id
    })
    
    return {"message": f"User {user_id} suspended successfully"}


@router.post("/users/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = True
    db.commit()
    
    log_audit(db, current_user.id, "activate_user", "admin", {
        "target_user_id": user_id
    })
    
    return {"message": f"User {user_id} activated successfully"}


@router.post("/users/{user_id}/escalate")
def manual_escalation(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["ADMIN"]))
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create emergency notification
    create_notification(
        db,
        user_id,
        NotificationType.EMERGENCY,
        "Manual Escalation",
        f"Admin {current_user.full_name} has manually escalated your case."
    )
    
    log_audit(db, current_user.id, "manual_escalation", "admin", {
        "target_user_id": user_id
    })
    
    return {"message": f"Escalation triggered for user {user_id}"}