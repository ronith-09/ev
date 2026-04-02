from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models.credit_history import CreditHistory
from app.models.vehicle import Vehicle
from app.schemas.credit_history import CreditHistoryCreate, CreditSummaryResponse
from typing import List, Optional


class CreditService:
    """Service for managing credits per vehicle"""

    @staticmethod
    def add_credit_entry(
        db: Session,
        vehicle_id: int,
        credits: float,
        rupees: float,
        km: float,
        screenshot_id: Optional[int] = None,
    ) -> CreditHistory:
        """Add a credit entry for a vehicle"""
        db_entry = CreditHistory(
            vehicle_id=vehicle_id,
            screenshot_id=screenshot_id,
            km=km,
            credits=credits,
            rupees=rupees,
        )
        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)
        return db_entry

    @staticmethod
    def get_vehicle_credit_history(
        db: Session,
        vehicle_id: int,
        user_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[CreditHistory]:
        """Get credit history for a specific vehicle"""
        query = db.query(CreditHistory).filter(CreditHistory.vehicle_id == vehicle_id)

        if user_id is not None:
            # Verify user ownership of the vehicle
            query = query.join(Vehicle).filter(Vehicle.user_id == user_id)

        return query.order_by(CreditHistory.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_credit_summary(db: Session, vehicle_id: int, user_id: Optional[int] = None) -> Optional[dict]:
        """Get credit summary for a vehicle"""
        query = db.query(
            func.sum(CreditHistory.credits).label("total_credits"),
            func.sum(CreditHistory.rupees).label("total_rupees"),
            func.sum(CreditHistory.km).label("total_km"),
            func.count(CreditHistory.id).label("transaction_count"),
        ).filter(CreditHistory.vehicle_id == vehicle_id)

        if user_id is not None:
            query = query.join(Vehicle).filter(Vehicle.user_id == user_id)

        result = query.first()

        if result:
            return {
                "vehicle_id": vehicle_id,
                "total_credits": result.total_credits or 0.0,
                "total_rupees": result.total_rupees or 0.0,
                "total_km": result.total_km or 0.0,
                "transaction_count": result.transaction_count or 0,
            }
        return {
            "vehicle_id": vehicle_id,
            "total_credits": 0.0,
            "total_rupees": 0.0,
            "total_km": 0.0,
            "transaction_count": 0,
        }

    @staticmethod
    def get_credit_history_count(db: Session, vehicle_id: int) -> int:
        """Get total number of credit entries for a vehicle"""
        return db.query(CreditHistory).filter(CreditHistory.vehicle_id == vehicle_id).count()

    @staticmethod
    def delete_credit_entry(db: Session, entry_id: int, vehicle_id: int) -> bool:
        """Delete a credit entry if it belongs to the vehicle"""
        db_entry = db.query(CreditHistory).filter(
            and_(CreditHistory.id == entry_id, CreditHistory.vehicle_id == vehicle_id)
        ).first()
        if db_entry:
            db.delete(db_entry)
            db.commit()
            return True
        return False

    @staticmethod
    def clear_vehicle_credits(db: Session, vehicle_id: int) -> int:
        """Clear all credit entries for a vehicle (admin only)"""
        deleted_count = db.query(CreditHistory).filter(CreditHistory.vehicle_id == vehicle_id).delete()
        db.commit()
        return deleted_count
