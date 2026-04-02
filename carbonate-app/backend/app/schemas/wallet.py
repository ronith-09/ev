from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WalletBase(BaseModel):
    vehicle_id: int
    wallet_name: str


class WalletCreate(WalletBase):
    pass


class WalletResponse(BaseModel):
    id: int
    vehicle_id: int
    wallet_name: str
    total_credits: float
    total_rupees: float
    created_at: datetime

    class Config:
        from_attributes = True


class WalletUpdate(BaseModel):
    total_credits: Optional[float] = None
    total_rupees: Optional[float] = None


class WalletDetailResponse(WalletResponse):
    """Wallet with associated vehicle details"""
    vehicle_name: str
    vehicle_number: str

    class Config:
        from_attributes = True
