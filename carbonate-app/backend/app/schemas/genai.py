from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel


class EVExtraction(BaseModel):
    odo_km: Optional[float]
    battery_percent: Optional[float]
    range_km: Optional[float]
    lock_status: Optional[Literal["locked", "unlocked", "connecting"]]
    last_synced: Optional[str]


class GeminiDebugInfo(BaseModel):
    raw_response: Optional[str]
    parse_error: Optional[str]
    parsed_json: Optional[Dict[str, Any]]


class GeminiExtractionResponse(BaseModel):
    success: bool
    data: EVExtraction
    debug: GeminiDebugInfo
