from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum


class VehicleType(str, Enum):
    two_wheeler = "2-wheeler"
    three_wheeler = "3-wheeler"


class VehicleStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class VehicleBase(BaseModel):
    vehicle_name: str
    vehicle_number: str
    vehicle_type: VehicleType


class VehicleCreate(VehicleBase):
    pass


class VehicleResponse(VehicleBase):
    id: int
    user_id: int
    status: VehicleStatus
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleListResponse(BaseModel):
    """Response for listing all user vehicles"""
    id: int
    vehicle_name: str
    vehicle_number: str
    vehicle_type: VehicleType
    status: VehicleStatus
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleDetailResponse(VehicleResponse):
    """Detailed vehicle response with wallet and credits"""
    wallet_id: Optional[int] = None
    total_credits: float = 0.0
    total_rupees: float = 0.0

    class Config:
        from_attributes = True
