from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from datetime import datetime, timedelta

from app.core.dependencies import get_current_admin, get_db
from app.models.user import User, UserRole
from app.models.registration import VehicleRegistration, RegistrationStatus
from app.models.vehicle import Vehicle, VehicleStatus
from app.models.admin_action import AdminAction, AdminActionType
from app.models.screenshot import Screenshot
from app.models.wallet import Wallet
from app.models.credit_history import CreditHistory
from app.models.payout import Payout, PayoutStatus
from app.schemas.admin import (
    RegistrationListResponse,
    RegistrationDetailResponse,
    RegistrationApproveRequest,
    RegistrationRejectRequest,
    UserListResponse,
    PayoutListResponse,
    PayoutProcessRequest,
    AnalyticsDashboardResponse,
    DailyStatsResponse,
    UploadListResponse,
    CreditLogResponse,
)
from app.schemas.wallet import WalletResponse

router = APIRouter(prefix="/admin", tags=["admin"])
CARBON_CREDIT_RATE_PER_KM = 0.064 / 1000
RUPEES_PER_CREDIT = 800


def build_public_upload_url(path: str) -> str:
    if not path:
        return ""
    normalized = path.replace("\\", "/").lstrip("/")
    return f"/{normalized}"


def verify_admin(admin: User = Depends(get_current_admin)) -> User:
    """Verify that the user is an admin"""
    return admin


def calculate_credit_values(km: float) -> tuple[float, float]:
    credits = round(km * CARBON_CREDIT_RATE_PER_KM, 4)
    rupees = round(credits * RUPEES_PER_CREDIT, 2)
    return credits, rupees


# ─── REGISTRATIONS ENDPOINTS ───────────────────────────────────────────────

@router.get("/registrations", response_model=List[RegistrationListResponse])
async def list_registrations(
    status_filter: str = None,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """List all vehicle registrations"""
    query = db.query(VehicleRegistration)
    
    if status_filter:
        try:
            filter_status = RegistrationStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid registration status filter"
            )
        query = query.filter(VehicleRegistration.status == filter_status)
    
    registrations = query.order_by(VehicleRegistration.created_at.desc()).all()
    return registrations


@router.get("/registrations/{reg_id}", response_model=RegistrationDetailResponse)
async def get_registration_detail(
    reg_id: int,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get registration details"""
    registration = db.query(VehicleRegistration).filter(
        VehicleRegistration.id == reg_id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    return registration


@router.post("/registrations/{reg_id}/approve")
async def approve_registration(
    reg_id: int,
    request: RegistrationApproveRequest,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Approve a vehicle registration"""
    registration = db.query(VehicleRegistration).filter(
        VehicleRegistration.id == reg_id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    if registration.status != RegistrationStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending registrations can be approved"
        )

    try:
        vehicle = Vehicle(
            user_id=registration.user_id,
            vehicle_name=registration.vehicle_name,
            vehicle_number=registration.vehicle_number,
            vehicle_type=registration.vehicle_type,
            status=VehicleStatus.approved
        )
        db.add(vehicle)
        db.flush()

        wallet = Wallet(
            vehicle_id=vehicle.id,
            wallet_name=f"{registration.vehicle_name} ({registration.vehicle_number})",
            total_credits=0.0,
            total_rupees=0.0
        )
        db.add(wallet)
        db.flush()

        admin_action = AdminAction(
            admin_user_id=admin.id,
            vehicle_id=vehicle.id,
            action=AdminActionType.approve,
            note=f"Registration {registration.id} approved"
        )
        db.add(admin_action)
        db.flush()

        registration.status = RegistrationStatus.APPROVED
        registration.approved_at = datetime.utcnow()
        registration.approved_by_admin_id = admin_action.id

        db.commit()
        db.refresh(registration)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve registration"
        ) from exc

    return {
        "message": "Registration approved",
        "vehicle_id": vehicle.id,
        "wallet_id": wallet.id
    }


@router.post("/registrations/{reg_id}/reject")
async def reject_registration(
    reg_id: int,
    request: RegistrationRejectRequest,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Reject a vehicle registration"""
    registration = db.query(VehicleRegistration).filter(
        VehicleRegistration.id == reg_id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    if registration.status != RegistrationStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending registrations can be rejected"
        )

    try:
        registration.status = RegistrationStatus.REJECTED
        registration.rejection_reason = request.rejection_reason
        db.commit()
        db.refresh(registration)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reject registration"
        ) from exc

    return {"message": "Registration rejected"}


# ─── USERS ENDPOINTS ───────────────────────────────────────────────────────

@router.get("/users", response_model=List[UserListResponse])
async def list_users(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """List all users"""
    users = db.query(User).filter(User.role == UserRole.user).all()
    
    result = []
    for user in users:
        vehicle_count = db.query(Vehicle).filter(Vehicle.user_id == user.id).count()
        result.append({
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "created_at": user.created_at,
            "vehicle_count": vehicle_count
        })
    
    return result


@router.get("/users/{user_id}")
async def get_user_detail(
    user_id: int,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get user details with vehicles and wallet balance"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    vehicles = db.query(Vehicle).filter(Vehicle.user_id == user_id).all()
    
    total_credits = 0.0
    total_rupees = 0.0
    
    for vehicle in vehicles:
        wallet = db.query(Wallet).filter(Wallet.vehicle_id == vehicle.id).first()
        if wallet:
            total_credits += wallet.total_credits
            total_rupees += wallet.total_rupees
    
    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "created_at": user.created_at,
        "vehicles": len(vehicles),
        "total_balance_credits": total_credits,
        "total_balance_rupees": total_rupees
    }


# ─── PAYOUTS ENDPOINTS ───────────────────────────────────────────────────

@router.get("/payouts", response_model=List[PayoutListResponse])
async def list_payouts(
    status_filter: str = None,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """List all payouts"""
    query = db.query(Payout)
    
    if status_filter:
        query = query.filter(Payout.status == status_filter)
    
    payouts = query.order_by(Payout.created_at.desc()).all()
    return payouts


@router.get("/wallets", response_model=List[WalletResponse])
async def list_wallets(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db),
):
    """List all wallets"""
    wallets = db.query(Wallet).all()
    return wallets


@router.post("/payouts/{payout_id}/process")
async def process_payout(
    payout_id: int,
    request: PayoutProcessRequest,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Process a payout"""
    payout = db.query(Payout).filter(Payout.id == payout_id).first()
    
    if not payout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payout not found"
        )
    
    payout.status = PayoutStatus.PROCESSED
    payout.processed_at = datetime.utcnow()
    payout.processed_by_admin_id = admin.id
    payout.notes = request.notes
    
    db.commit()
    
    return {"message": "Payout processed"}


# ─── ANALYTICS ENDPOINTS ───────────────────────────────────────────────────

@router.get("/analytics/dashboard", response_model=AnalyticsDashboardResponse)
async def get_dashboard_analytics(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get dashboard analytics"""
    total_users = db.query(User).filter(User.role == UserRole.user).count()
    total_vehicles = db.query(Vehicle).count()
    pending_registrations = db.query(VehicleRegistration).filter(
        VehicleRegistration.status == RegistrationStatus.PENDING
    ).count()
    pending_payouts = db.query(Payout).filter(
        Payout.status == PayoutStatus.PENDING
    ).count()
    
    # Calculate total credits and rupees
    wallets = db.query(Wallet).all()
    total_credits = sum(w.total_credits for w in wallets)
    total_rupees = sum(w.total_rupees for w in wallets)
    
    return {
        "total_users": total_users,
        "total_vehicles": total_vehicles,
        "total_credits": total_credits,
        "total_rupees": total_rupees,
        "pending_registrations": pending_registrations,
        "pending_payouts": pending_payouts
    }


@router.get("/analytics/daily-stats", response_model=List[DailyStatsResponse])
async def get_daily_stats(
    days: int = 7,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get daily statistics for the past N days"""
    result = []
    
    for i in range(days):
        date = datetime.utcnow().date() - timedelta(days=i)
        
        # Get credits for the day
        credits_data = db.query(CreditHistory).filter(
            CreditHistory.created_at >= datetime.combine(date, datetime.min.time()),
            CreditHistory.created_at <= datetime.combine(date, datetime.max.time())
        ).all()
        
        total_credits = sum(c.credits for c in credits_data)
        total_rupees = sum(c.rupees for c in credits_data)
        total_km = sum(c.km for c in credits_data)
        transaction_count = len(credits_data)
        
        result.append({
            "date": date.isoformat(),
            "credits": total_credits,
            "rupees": total_rupees,
            "km": total_km,
            "transactions": transaction_count
        })
    
    return result


@router.post("/system-history")
async def get_system_history(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get system action history"""
    actions = db.query(AdminAction).order_by(AdminAction.created_at.desc()).limit(100).all()
    
    return [{
        "id": a.id,
        "action": a.action,
        "detail": f"Vehicle: {a.vehicle.vehicle_number if a.vehicle else 'N/A'}",
        "timestamp": a.created_at
    } for a in actions]


@router.get("/uploads", response_model=List[UploadListResponse])
async def list_uploads(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """List recent screenshot uploads"""
    uploads = (
        db.query(Screenshot)
        .options(
            joinedload(Screenshot.vehicle).joinedload(Vehicle.owner),
            joinedload(Screenshot.credit_entries),
        )
        .order_by(Screenshot.uploaded_at.desc())
        .limit(100)
        .all()
    )

    result = []
    for screenshot in uploads:
        vehicle = screenshot.vehicle
        owner = vehicle.owner if vehicle else None
        latest_credit = max(
            screenshot.credit_entries,
            key=lambda entry: entry.created_at or datetime.min,
            default=None,
        )
        result.append({
            "id": screenshot.id,
            "vehicle_id": screenshot.vehicle_id,
            "vehicle_name": vehicle.vehicle_name if vehicle else "Unknown",
            "vehicle_number": vehicle.vehicle_number if vehicle else "N/A",
            "vehicle_type": vehicle.vehicle_type.value if vehicle and vehicle.vehicle_type else "Unknown",
            "user": owner.username if owner else "Unknown",
            "km": screenshot.extracted_km,
            "battery_percent": screenshot.battery_percent,
            "range_km": screenshot.range_km,
            "approval_status": "approved" if latest_credit else "pending",
            "approved_at": latest_credit.created_at if latest_credit else None,
            "credits_awarded": latest_credit.credits if latest_credit else 0.0,
            "rupees_awarded": latest_credit.rupees if latest_credit else 0.0,
            "uploaded_at": screenshot.uploaded_at,
            "image_url": build_public_upload_url(screenshot.image_url),
        })

    return result


@router.get("/credits/logs", response_model=List[CreditLogResponse])
async def get_credit_logs(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get exact approved credit entries for admin monitoring."""
    entries = (
        db.query(CreditHistory)
        .options(joinedload(CreditHistory.vehicle).joinedload(Vehicle.owner))
        .order_by(CreditHistory.created_at.desc())
        .limit(100)
        .all()
    )

    result = []
    for entry in entries:
        vehicle = entry.vehicle
        owner = vehicle.owner if vehicle else None
        result.append({
            "id": entry.id,
            "vehicle_id": entry.vehicle_id,
            "screenshot_id": entry.screenshot_id,
            "user": owner.username if owner else "Unknown",
            "vehicle_name": vehicle.vehicle_name if vehicle else "Unknown",
            "vehicle_number": vehicle.vehicle_number if vehicle else "N/A",
            "km": entry.km,
            "credits": entry.credits,
            "rupees": entry.rupees,
            "created_at": entry.created_at,
        })

    return result


@router.post("/uploads/{screenshot_id}/approve")
async def approve_upload(
    screenshot_id: int,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db),
):
    """Approve a screenshot upload and convert it into wallet credits."""
    screenshot = (
        db.query(Screenshot)
        .options(
            joinedload(Screenshot.vehicle),
            joinedload(Screenshot.credit_entries),
        )
        .filter(Screenshot.id == screenshot_id)
        .first()
    )

    if not screenshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Screenshot not found",
        )

    vehicle = screenshot.vehicle
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found for screenshot",
        )

    if screenshot.credit_entries:
        existing_credit = screenshot.credit_entries[0]
        return {
            "message": "Screenshot already approved",
            "screenshot_id": screenshot.id,
            "vehicle_id": screenshot.vehicle_id,
            "credits": existing_credit.credits,
            "rupees": existing_credit.rupees,
        }

    if screenshot.extracted_km is None or screenshot.extracted_km <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Screenshot must have a valid extracted odometer reading before approval",
        )

    wallet = db.query(Wallet).filter(Wallet.vehicle_id == screenshot.vehicle_id).first()
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found for screenshot vehicle",
        )

    credits, rupees = calculate_credit_values(screenshot.extracted_km)

    try:
        credit_entry = CreditHistory(
            vehicle_id=screenshot.vehicle_id,
            screenshot_id=screenshot.id,
            km=screenshot.extracted_km,
            credits=credits,
            rupees=rupees,
        )
        db.add(credit_entry)

        wallet.total_credits += credits
        wallet.total_rupees += rupees
        screenshot.last_synced = datetime.utcnow()

        admin_action = AdminAction(
            admin_user_id=admin.id,
            vehicle_id=screenshot.vehicle_id,
            action=AdminActionType.approve,
            note=f"Screenshot {screenshot.id} approved for {credits} credits",
        )
        db.add(admin_action)

        db.commit()
        db.refresh(credit_entry)
        db.refresh(wallet)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve screenshot upload",
        ) from exc

    return {
        "message": "Screenshot approved",
        "screenshot_id": screenshot.id,
        "vehicle_id": screenshot.vehicle_id,
        "credits": credit_entry.credits,
        "rupees": credit_entry.rupees,
        "wallet_total_credits": wallet.total_credits,
        "wallet_total_rupees": wallet.total_rupees,
    }
