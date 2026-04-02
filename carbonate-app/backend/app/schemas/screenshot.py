from pydantic import BaseModel
from datetime import datetime
from typing import Any, Dict, Optional


class ScreenshotUploadResponse(BaseModel):
    id: int
    vehicle_id: int
    image_url: str
    extracted_km: Optional[float] = None
    battery_percent: Optional[float] = None
    range_km: Optional[float] = None
    lock_status: Optional[str] = None
    gemini_debug: Optional[Dict[str, Any]] = None
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ScreenshotListResponse(BaseModel):
    id: int
    vehicle_id: int
    image_url: str
    extracted_km: Optional[float] = None
    lock_status: Optional[str] = None
    uploaded_at: datetime
    gemini_debug: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class ScreenshotDetailResponse(BaseModel):
    id: int
    vehicle_id: int
    image_url: str
    extracted_km: Optional[float] = None
    battery_percent: Optional[float] = None
    range_km: Optional[float] = None
    lock_status: Optional[str] = None
    last_synced: Optional[datetime] = None
    gemini_debug: Optional[Dict[str, Any]] = None
    uploaded_at: datetime

    class Config:
        from_attributes = True


class OCRProcessRequest(BaseModel):
    screenshot_id: int
