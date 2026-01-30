from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_living_alone = Column(Boolean, default=False)
    timezone = Column(String, default="UTC")
    preferred_checkin_time = Column(String, nullable=True)  # HH:MM format
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    roles = relationship("UserRole", back_populates="user")
    checkins = relationship("CheckIn", back_populates="user")
    emergency_contacts = relationship("EmergencyContact", back_populates="user")
    notifications = relationship("Notification", back_populates="user")