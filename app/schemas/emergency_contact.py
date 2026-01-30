from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class EmergencyContactBase(BaseModel):
    name: str
    relationship_type: str
    phone: str
    email: Optional[EmailStr] = None
    priority: int = 1


class EmergencyContactCreate(EmergencyContactBase):
    pass


class EmergencyContactUpdate(BaseModel):
    name: Optional[str] = None
    relationship_type: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None


class EmergencyContactResponse(EmergencyContactBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True