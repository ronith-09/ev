from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id            = Column(Integer, primary_key=True, index=True)
    vehicle_id    = Column(Integer, ForeignKey("vehicles.id", ondelete="CASCADE"),
                           unique=True, nullable=False, index=True)
    wallet_name   = Column(String(200), nullable=False)   # vehicle_name + vehicle_number
    total_credits = Column(Float, default=0.0, nullable=False)
    total_rupees  = Column(Float, default=0.0, nullable=False)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vehicle = relationship("Vehicle", back_populates="wallet")

    def __repr__(self):
        return (f"<Wallet id={self.id} vehicle_id={self.vehicle_id} "
                f"credits={self.total_credits} ₹={self.total_rupees}>")
