import enum

from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class UserRole(str, enum.Enum):
    user  = "user"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role          = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vehicles      = relationship("Vehicle", back_populates="owner",
                                  cascade="all, delete-orphan", lazy="selectin")
    admin_actions = relationship("AdminAction", back_populates="admin_user",
                                  foreign_keys="AdminAction.admin_user_id",
                                  lazy="selectin")
    vehicle_registrations = relationship("VehicleRegistration", back_populates="user",
                                         cascade="all, delete-orphan", lazy="selectin")
    payouts = relationship("Payout", back_populates="user",
                          cascade="all, delete-orphan", lazy="selectin")

    def __repr__(self):
        return f"<User id={self.id} username={self.username} role={self.role}>"
