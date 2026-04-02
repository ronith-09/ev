from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db, get_current_user_id_dep
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleResponse,
    VehicleListResponse,
    VehicleDetailResponse,
)
from app.services.vehicle_service import VehicleService
from app.services.wallet_service import WalletService

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def register_vehicle(
    vehicle_data: VehicleCreate,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Register a new vehicle for the current user"""
    # Check if vehicle number already exists
    existing_vehicle = VehicleService.get_vehicle_by_number(db, vehicle_data.vehicle_number)
    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle with this registration number already exists",
        )

    vehicle = VehicleService.create_vehicle(db, user_id, vehicle_data)
    return vehicle


@router.get("/my", response_model=List[VehicleListResponse])
async def get_user_vehicles(
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get all vehicles registered by the current user"""
    vehicles = VehicleService.get_user_vehicles(db, user_id)
    return vehicles


@router.get("/{vehicle_id}", response_model=VehicleDetailResponse)
async def get_vehicle_details(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Get details of a specific vehicle if owned by current user"""
    vehicle = VehicleService.get_vehicle_by_id(db, vehicle_id, user_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )

    # Get wallet information
    wallet = WalletService.get_wallet_by_vehicle(db, vehicle_id, user_id)
    
    return {
        "id": vehicle.id,
        "user_id": vehicle.user_id,
        "vehicle_name": vehicle.vehicle_name,
        "vehicle_number": vehicle.vehicle_number,
        "vehicle_type": vehicle.vehicle_type,
        "status": vehicle.status,
        "created_at": vehicle.created_at,
        "wallet_id": wallet.id if wallet else None,
        "total_credits": wallet.total_credits if wallet else 0.0,
        "total_rupees": wallet.total_rupees if wallet else 0.0,
    }


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vehicle(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    """Delete a vehicle (only if it belongs to current user)"""
    success = VehicleService.delete_vehicle(db, vehicle_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found or does not belong to you",
        )
    return None
