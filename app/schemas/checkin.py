from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.checkin import CheckInStatus


class CheckInCreate(BaseModel):
    status: CheckInStatus
    note: Optional[str] = None


class CheckInResponse(BaseModel):
    id: int
    user_id: int
    status: CheckInStatus
    note: Optional[str]
    checkin_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class CheckInStats(BaseModel):
    total_checkins: int
    last_checkin: Optional[datetime]
    streak_days: int
    missed_days: int