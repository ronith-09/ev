from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class Screenshot(Base):
    __tablename__ = "screenshots"

    id              = Column(Integer, primary_key=True, index=True)
    vehicle_id      = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"),
                             nullable=False, index=True)
    image_url       = Column(String(500), nullable=False)
    extracted_km    = Column(Float, nullable=True)   # filled after OCR
    battery_percent = Column(Float, nullable=True)
    range_km        = Column(Float, nullable=True)
    lock_status     = Column(String(50), nullable=True)
    last_synced     = Column(DateTime(timezone=True), nullable=True)
    uploaded_at     = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vehicle        = relationship("Vehicle", back_populates="screenshots")
    credit_entries = relationship("CreditHistory", back_populates="screenshot",
                                  lazy="selectin")

    def __repr__(self):
        return (f"<Screenshot id={self.id} vehicle_id={self.vehicle_id} "
                f"km={self.extracted_km}>")
