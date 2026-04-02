from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.vehicle import Vehicle
from app.models.wallet import Wallet
from app.schemas.vehicle import VehicleCreate, VehicleResponse, VehicleListResponse
from typing import List, Optional


class VehicleService:
    """Service for managing vehicles"""

    @staticmethod
    def create_vehicle(db: Session, user_id: int, vehicle_data: VehicleCreate) -> Vehicle:
        """Create a new vehicle for a user"""
        db_vehicle = Vehicle(
            user_id=user_id,
            vehicle_name=vehicle_data.vehicle_name,
            vehicle_number=vehicle_data.vehicle_number,
            vehicle_type=vehicle_data.vehicle_type,
        )
        db.add(db_vehicle)
        db.flush()

        # Create wallet for the vehicle
        wallet = Wallet(
            vehicle_id=db_vehicle.id,
            wallet_name=f"{vehicle_data.vehicle_name} ({vehicle_data.vehicle_number})",
            total_credits=0.0,
            total_rupees=0.0,
        )
        db.add(wallet)
        db.commit()
        db.refresh(db_vehicle)
        return db_vehicle

    @staticmethod
    def get_user_vehicles(db: Session, user_id: int) -> List[Vehicle]:
        """Get all vehicles for a user"""
        return db.query(Vehicle).filter(Vehicle.user_id == user_id).all()

    @staticmethod
    def get_vehicle_by_id(db: Session, vehicle_id: int, user_id: Optional[int] = None) -> Optional[Vehicle]:
        """Get a specific vehicle, optionally verify ownership"""
        query = db.query(Vehicle).filter(Vehicle.id == vehicle_id)
        if user_id is not None:
            query = query.filter(Vehicle.user_id == user_id)
        return query.first()

    @staticmethod
    def get_vehicle_by_number(db: Session, vehicle_number: str) -> Optional[Vehicle]:
        """Get vehicle by registration number"""
        return db.query(Vehicle).filter(Vehicle.vehicle_number == vehicle_number).first()

    @staticmethod
    def update_vehicle_status(db: Session, vehicle_id: int, status: str) -> Optional[Vehicle]:
        """Update vehicle approval status"""
        db_vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if db_vehicle:
            db_vehicle.status = status
            db.commit()
            db.refresh(db_vehicle)
        return db_vehicle

    @staticmethod
    def delete_vehicle(db: Session, vehicle_id: int, user_id: int) -> bool:
        """Delete a vehicle if it belongs to the user"""
        db_vehicle = db.query(Vehicle).filter(
            and_(Vehicle.id == vehicle_id, Vehicle.user_id == user_id)
        ).first()
        if db_vehicle:
            db.delete(db_vehicle)
            db.commit()
            return True
        return False

    @staticmethod
    def get_vehicle_count(db: Session, user_id: int) -> int:
        """Get number of vehicles registered by user"""
        return db.query(Vehicle).filter(Vehicle.user_id == user_id).count()
