import enum

from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class VehicleType(str, enum.Enum):
    two_wheeler   = "2-wheeler"
    three_wheeler = "3-wheeler"


class VehicleStatus(str, enum.Enum):
    pending  = "pending"
    approved = "approved"
    rejected = "rejected"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                            nullable=False, index=True)
    vehicle_name   = Column(String(150), nullable=False)
    vehicle_number = Column(String(50),  unique=True, nullable=False, index=True)
    vehicle_type   = Column(Enum(VehicleType),   nullable=False)
    status         = Column(Enum(VehicleStatus), default=VehicleStatus.pending,
                            nullable=False)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner          = relationship("User",          back_populates="vehicles")
    screenshots    = relationship("Screenshot",    back_populates="vehicle",
                                  cascade="all, delete-orphan", lazy="selectin")
    wallet         = relationship("Wallet",        back_populates="vehicle",
                                  uselist=False, cascade="all, delete-orphan",
                                  lazy="selectin")
    credit_history = relationship("CreditHistory", back_populates="vehicle",
                                  cascade="all, delete-orphan", lazy="selectin")
    admin_actions  = relationship("AdminAction",   back_populates="vehicle",
                                  lazy="selectin")

    def __repr__(self):
        return (f"<Vehicle id={self.id} number={self.vehicle_number} "
                f"status={self.status}>")
