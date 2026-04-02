import enum

from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class AdminActionType(str, enum.Enum):
    approve = "approve"
    reject  = "reject"


class AdminAction(Base):
    __tablename__ = "admin_actions"

    id            = Column(Integer, primary_key=True, index=True)
    admin_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"),
                           nullable=True, index=True)
    vehicle_id    = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"),
                           nullable=False, index=True)
    action        = Column(Enum(AdminActionType), nullable=False)
    note          = Column(Text, nullable=True)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    admin_user = relationship("User",    back_populates="admin_actions",
                               foreign_keys=[admin_user_id])
    vehicle    = relationship("Vehicle", back_populates="admin_actions")

    def __repr__(self):
        return (f"<AdminAction id={self.id} admin={self.admin_user_id} "
                f"vehicle={self.vehicle_id} action={self.action}>")
