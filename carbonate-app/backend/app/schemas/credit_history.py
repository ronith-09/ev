from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CreditHistoryBase(BaseModel):
    vehicle_id: int
    km: float
    credits: float
    rupees: float


class CreditHistoryCreate(CreditHistoryBase):
    screenshot_id: Optional[int] = None


class CreditHistoryResponse(BaseModel):
    id: int
    vehicle_id: int
    screenshot_id: Optional[int]
    km: float
    credits: float
    rupees: float
    created_at: datetime

    class Config:
        from_attributes = True


class CreditHistoryListResponse(CreditHistoryResponse):
    """Credit history with pagination support"""
    pass


class CreditSummaryResponse(BaseModel):
    """Summary of credits and rupees for a vehicle"""
    vehicle_id: int
    total_credits: float
    total_rupees: float
    total_km: float
    transaction_count: int

    class Config:
        from_attributes = True
