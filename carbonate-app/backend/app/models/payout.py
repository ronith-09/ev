from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.database import Base


class PayoutStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


class Payout(Base):
    __tablename__ = "payouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    amount = Column(Float, nullable=False)  # in rupees
    status = Column(Enum(PayoutStatus), default=PayoutStatus.PENDING)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    processed_by_admin_id = Column(Integer, ForeignKey("admin_actions.id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="payouts")
    vehicle = relationship("Vehicle")


class PayoutResponse:
    """Response model for payout"""
    pass
