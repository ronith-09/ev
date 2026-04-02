from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.wallet import Wallet
from app.models.vehicle import Vehicle
from app.schemas.wallet import WalletCreate, WalletResponse, WalletUpdate
from typing import Optional


class WalletService:
    """Service for managing wallets (per vehicle)"""

    @staticmethod
    def get_wallet_by_vehicle(db: Session, vehicle_id: int, user_id: Optional[int] = None) -> Optional[Wallet]:
        """Get wallet for a specific vehicle, optionally verify user ownership"""
        query = db.query(Wallet).filter(Wallet.vehicle_id == vehicle_id)
        
        if user_id is not None:
            # Join with vehicle to verify user ownership
            query = query.join(Vehicle).filter(Vehicle.user_id == user_id)
        
        return query.first()

    @staticmethod
    def create_wallet(db: Session, vehicle_id: int, wallet_name: str) -> Wallet:
        """Create a wallet for a vehicle"""
        db_wallet = Wallet(
            vehicle_id=vehicle_id,
            wallet_name=wallet_name,
            total_credits=0.0,
            total_rupees=0.0,
        )
        db.add(db_wallet)
        db.commit()
        db.refresh(db_wallet)
        return db_wallet

    @staticmethod
    def add_credits(db: Session, vehicle_id: int, credits: float, rupees: float) -> Optional[Wallet]:
        """Add credits and rupees to a vehicle's wallet"""
        db_wallet = db.query(Wallet).filter(Wallet.vehicle_id == vehicle_id).first()
        if db_wallet:
            db_wallet.total_credits += credits
            db_wallet.total_rupees += rupees
            db.commit()
            db.refresh(db_wallet)
        return db_wallet

    @staticmethod
    def deduct_credits(db: Session, vehicle_id: int, credits: float, rupees: float) -> Optional[Wallet]:
        """Deduct credits and rupees from a vehicle's wallet"""
        db_wallet = db.query(Wallet).filter(Wallet.vehicle_id == vehicle_id).first()
        if db_wallet:
            if db_wallet.total_credits >= credits and db_wallet.total_rupees >= rupees:
                db_wallet.total_credits -= credits
                db_wallet.total_rupees -= rupees
                db.commit()
                db.refresh(db_wallet)
                return db_wallet
        return None

    @staticmethod
    def get_wallet_summary(db: Session, vehicle_id: int, user_id: Optional[int] = None) -> Optional[dict]:
        """Get wallet summary for a vehicle"""
        wallet = WalletService.get_wallet_by_vehicle(db, vehicle_id, user_id)
        if wallet:
            return {
                "id": wallet.id,
                "vehicle_id": wallet.vehicle_id,
                "wallet_name": wallet.wallet_name,
                "total_credits": wallet.total_credits,
                "total_rupees": wallet.total_rupees,
                "created_at": wallet.created_at,
            }
        return None

    @staticmethod
    def update_wallet(db: Session, vehicle_id: int, wallet_data: WalletUpdate) -> Optional[Wallet]:
        """Update wallet data"""
        db_wallet = db.query(Wallet).filter(Wallet.vehicle_id == vehicle_id).first()
        if db_wallet:
            if wallet_data.total_credits is not None:
                db_wallet.total_credits = wallet_data.total_credits
            if wallet_data.total_rupees is not None:
                db_wallet.total_rupees = wallet_data.total_rupees
            db.commit()
            db.refresh(db_wallet)
        return db_wallet

    @staticmethod
    def delete_wallet(db: Session, vehicle_id: int) -> bool:
        """Delete a wallet"""
        db_wallet = db.query(Wallet).filter(Wallet.vehicle_id == vehicle_id).first()
        if db_wallet:
            db.delete(db_wallet)
            db.commit()
            return True
        return False
