from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.database import Base


class RegistrationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class VehicleRegistration(Base):
    __tablename__ = "vehicle_registrations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vehicle_name = Column(String, nullable=False)
    vehicle_number = Column(String, nullable=False, unique=True)
    vehicle_type = Column(String, nullable=False)  # "2-wheeler", "3-wheeler", "4-wheeler"
    odometer_reading = Column(String, nullable=False)  # km reading from proof
    proof_screenshot_id = Column(Integer, ForeignKey("screenshots.id"), nullable=True)
    status = Column(Enum(RegistrationStatus), default=RegistrationStatus.PENDING)
    rejection_reason = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    approved_by_admin_id = Column(Integer, ForeignKey("admin_actions.id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="vehicle_registrations")
    screenshot = relationship("Screenshot")


class VehicleRegistrationResponse:
    """Response model for registration"""
    pass
