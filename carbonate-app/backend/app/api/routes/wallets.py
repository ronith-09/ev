from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db, get_current_user_id_dep
from app.schemas.wallet import WalletResponse
from app.schemas.credit_history import CreditHistoryResponse, CreditSummaryResponse
from app.services.wallet_service import WalletService
from app.services.credit_service import CreditService
from app.services.vehicle_service import VehicleService

router = APIRouter(prefix="/wallets", tags=["wallets"])


@router.get("/{vehicle_id}", response_model=WalletResponse)
async def get_vehicle_wallet(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get wallet for a specific vehicle if owned by current user"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    wallet = WalletService.get_wallet_by_vehicle(db, vehicle_id, user_id)
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found for this vehicle",
        )

    return wallet


@router.get("/{vehicle_id}/summary")
async def get_wallet_summary(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get wallet summary for a specific vehicle"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    summary = WalletService.get_wallet_summary(db, vehicle_id, user_id)
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found for this vehicle",
        )

    return summary
