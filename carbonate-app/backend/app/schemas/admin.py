from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from enum import Enum


class RegistrationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class PayoutStatus(str, Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


class RegistrationListResponse(BaseModel):
    id: int
    user_id: int
    vehicle_name: str
    vehicle_number: str
    vehicle_type: str
    odometer_reading: str
    status: RegistrationStatus
    created_at: datetime
    
    class Config:
        from_attributes = True


class RegistrationDetailResponse(BaseModel):
    id: int
    user_id: int
    vehicle_name: str
    vehicle_number: str
    vehicle_type: str
    odometer_reading: str
    proof_screenshot_id: Optional[int]
    status: RegistrationStatus
    rejection_reason: Optional[str]
    created_at: datetime
    approved_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class RegistrationApproveRequest(BaseModel):
    approved_by_admin_id: int


class RegistrationRejectRequest(BaseModel):
    rejection_reason: str
    rejected_by_admin_id: int


class UserListResponse(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime
    vehicle_count: Optional[int] = 0
    
    class Config:
        from_attributes = True


class PayoutListResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    status: PayoutStatus
    created_at: datetime
    processed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PayoutProcessRequest(BaseModel):
    admin_id: int
    notes: Optional[str] = None


class SystemHistoryResponse(BaseModel):
    id: int
    action: str
    detail: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


class AnalyticsDashboardResponse(BaseModel):
    total_users: int
    total_vehicles: int
    total_credits: float
    total_rupees: float
    pending_registrations: int
    pending_payouts: int


class DailyStatsResponse(BaseModel):
    date: str
    credits: float
    rupees: float
    km: float
    transactions: int


class CreditLogResponse(BaseModel):
    id: int
    vehicle_id: int
    screenshot_id: Optional[int] = None
    user: str
    vehicle_name: str
    vehicle_number: str
    km: float
    credits: float
    rupees: float
    created_at: datetime


class UploadListResponse(BaseModel):
    id: int
    vehicle_id: int
    vehicle_name: str
    vehicle_number: str
    user: str
    km: Optional[float] = None
    battery_percent: Optional[float] = None
    range_km: Optional[float] = None
    vehicle_type: Optional[str] = None
    approval_status: str
    approved_at: Optional[datetime] = None
    credits_awarded: float = 0.0
    rupees_awarded: float = 0.0
    uploaded_at: datetime
    image_url: str

    class Config:
        from_attributes = True
