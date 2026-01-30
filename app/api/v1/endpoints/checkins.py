from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, date, timedelta
from app.db.database import get_db
from app.db.redis_client import get_redis
from app.schemas.checkin import CheckInCreate, CheckInResponse, CheckInStats
from app.models.checkin import CheckIn
from app.models.user import User
from app.api.deps import get_current_active_user
from app.services.audit_service import log_audit
from app.services.notification_service import create_notification
from app.models.notification import NotificationType

router = APIRouter()


@router.post("/", response_model=CheckInResponse, status_code=status.HTTP_201_CREATED)
def create_checkin(
    checkin_in: CheckInCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    redis = Depends(get_redis)
):
    # Check if already checked in today
    today = date.today()
    existing_checkin = db.query(CheckIn).filter(
        and_(
            CheckIn.user_id == current_user.id,
            func.date(CheckIn.checkin_date) == today
        )
    ).first()
    
    if existing_checkin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already checked in today"
        )
    
    # Create check-in
    checkin = CheckIn(
        user_id=current_user.id,
        status=checkin_in.status,
        note=checkin_in.note,
        checkin_date=datetime.utcnow()
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)
    
    # Update Redis cache
    cache_key = f"checkin:user:{current_user.id}:date:{today}"
    redis.setex(cache_key, 86400, "1")  # Cache for 24 hours
    
    log_audit(db, current_user.id, "check-in", "checkin", {
        "status": checkin_in.status.value,
        "date": str(today)
    })
    
    # If NEED_HELP, create notification
    if checkin_in.status == "NEED_HELP":
        create_notification(
            db,
            current_user.id,
            NotificationType.WARNING,
            "Help Needed",
            f"User {current_user.full_name} has indicated they need help."
        )
    
    return checkin


@router.get("/", response_model=list[CheckInResponse])
def get_my_checkins(
    skip: int = 0,
    limit: int = 30,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    checkins = db.query(CheckIn).filter(
        CheckIn.user_id == current_user.id
    ).order_by(CheckIn.checkin_date.desc()).offset(skip).limit(limit).all()
    
    return checkins


@router.get("/stats", response_model=CheckInStats)
def get_checkin_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    total_checkins = db.query(func.count(CheckIn.id)).filter(
        CheckIn.user_id == current_user.id
    ).scalar()
    
    last_checkin = db.query(CheckIn).filter(
        CheckIn.user_id == current_user.id
    ).order_by(CheckIn.checkin_date.desc()).first()
    
    # Calculate streak
    streak_days = 0
    if last_checkin:
        current_date = date.today()
        check_date = last_checkin.checkin_date.date()
        
        if check_date == current_date or check_date == current_date - timedelta(days=1):
            streak_days = 1
            check_date = check_date - timedelta(days=1)
            
            while True:
                exists = db.query(CheckIn).filter(
                    and_(
                        CheckIn.user_id == current_user.id,
                        func.date(CheckIn.checkin_date) == check_date
                    )
                ).first()
                
                if exists:
                    streak_days += 1
                    check_date = check_date - timedelta(days=1)
                else:
                    break
    
    # Calculate missed days in last 30 days
    thirty_days_ago = date.today() - timedelta(days=30)
    checkin_dates = db.query(func.date(CheckIn.checkin_date)).filter(
        and_(
            CheckIn.user_id == current_user.id,
            CheckIn.checkin_date >= thirty_days_ago
        )
    ).distinct().all()
    
    checkin_dates_set = {d[0] for d in checkin_dates}
    expected_days = 30
    missed_days = expected_days - len(checkin_dates_set)
    
    return {
        "total_checkins": total_checkins,
        "last_checkin": last_checkin.checkin_date if last_checkin else None,
        "streak_days": streak_days,
        "missed_days": max(0, missed_days)
    }