from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.registration import VehicleRegistration, RegistrationStatus
from app.models.vehicle import Vehicle
from app.schemas.registration import VehicleRegistrationCreate, VehicleRegistrationResponse

router = APIRouter(prefix="/registrations", tags=["registrations"])


@router.post("", response_model=VehicleRegistrationResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle_registration(
    payload: VehicleRegistrationCreate,
    user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a new vehicle registration request"""
    existing_vehicle = db.query(Vehicle).filter(Vehicle.vehicle_number == payload.vehicle_number).first()
    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle already registered",
        )

    duplicate_request = (
        db.query(VehicleRegistration)
        .filter(VehicleRegistration.vehicle_number == payload.vehicle_number)
        .first()
    )
    if duplicate_request:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A registration request already exists for this vehicle",
        )

    registration = VehicleRegistration(
        user_id=user.id,
        vehicle_name=payload.vehicle_name,
        vehicle_number=payload.vehicle_number,
        vehicle_type=payload.vehicle_type,
        odometer_reading=payload.odometer_reading,
        proof_screenshot_id=payload.proof_screenshot_id,
        status=RegistrationStatus.PENDING,
    )
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


@router.get("/me", response_model=list[VehicleRegistrationResponse])
async def get_my_registrations(
    user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return registration requests submitted by the current user"""
    return (
        db.query(VehicleRegistration)
        .filter(VehicleRegistration.user_id == user.id)
        .order_by(VehicleRegistration.created_at.desc())
        .all()
    )
