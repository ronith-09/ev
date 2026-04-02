from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class CreditHistory(Base):
    __tablename__ = "credit_history"

    id            = Column(Integer, primary_key=True, index=True)
    vehicle_id    = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"),
                           nullable=False, index=True)
    screenshot_id = Column(Integer, ForeignKey("screenshots.id", ondelete="SET NULL"),
                           nullable=True, index=True)
    km            = Column(Float, nullable=False)
    credits       = Column(Float, nullable=False)   # (km × 0.064) / 1000
    rupees        = Column(Float, nullable=False)   # credits × 800
    created_at    = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vehicle    = relationship("Vehicle",    back_populates="credit_history")
    screenshot = relationship("Screenshot", back_populates="credit_entries")

    def __repr__(self):
        return (f"<CreditHistory id={self.id} vehicle_id={self.vehicle_id} "
                f"km={self.km} credits={self.credits} ₹={self.rupees}>")
