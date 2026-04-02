from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db, get_current_user_id_dep
from app.schemas.credit_history import (
    CreditHistoryResponse,
    CreditHistoryCreate,
    CreditSummaryResponse,
)
from app.services.credit_service import CreditService
from app.services.vehicle_service import VehicleService

router = APIRouter(prefix="/credits", tags=["credits"])


@router.get("/{vehicle_id}/history", response_model=List[CreditHistoryResponse])
async def get_vehicle_credit_history(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    """Get credit history for a specific vehicle if owned by current user"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    history = CreditService.get_vehicle_credit_history(db, vehicle_id, user_id, skip, limit)
    return history


@router.get("/{vehicle_id}/summary", response_model=CreditSummaryResponse)
async def get_credit_summary(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get credit summary for a specific vehicle"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    summary = CreditService.get_credit_summary(db, vehicle_id, user_id)
    return summary


@router.post("/{vehicle_id}/add", response_model=CreditHistoryResponse, status_code=status.HTTP_201_CREATED)
async def add_credit_entry(
    vehicle_id: int,
    credit_data: CreditHistoryCreate,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Add a credit entry to a vehicle's history"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    # Verify vehicle_id matches URL parameter
    if credit_data.vehicle_id != vehicle_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle ID mismatch",
        )

    entry = CreditService.add_credit_entry(
        db,
        vehicle_id=vehicle_id,
        km=credit_data.km,
        credits=credit_data.credits,
        rupees=credit_data.rupees,
        screenshot_id=credit_data.screenshot_id,
    )
    return entry


@router.get("/{vehicle_id}/count")
async def get_credit_count(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get total number of credit entries for a vehicle"""
    # Verify user owns this vehicle
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    count = CreditService.get_credit_history_count(db, vehicle_id)
    return {"count": count}
