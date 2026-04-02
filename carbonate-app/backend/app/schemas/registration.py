from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class VehicleRegistrationCreate(BaseModel):
    vehicle_name: str
    vehicle_number: str
    vehicle_type: str
    odometer_reading: str
    proof_screenshot_id: Optional[int] = None


class VehicleRegistrationResponse(BaseModel):
    id: int
    user_id: int
    vehicle_name: str
    vehicle_number: str
    vehicle_type: str
    odometer_reading: str
    status: str
    rejection_reason: Optional[str] = None
    proof_screenshot_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
