import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user_id_dep, get_db
from app.models.screenshot import Screenshot
from app.models.vehicle import Vehicle
from app.schemas.screenshot import (
    ScreenshotUploadResponse,
    ScreenshotListResponse,
    ScreenshotDetailResponse,
)
from app.services.extractor_service import NexonExtractor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/screenshots", tags=["screenshots"])
UPLOAD_DIR = Path(settings.UPLOAD_DIR)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Initialize extractor
extractor = NexonExtractor()


def build_screenshot_url(path: str) -> str:
    if not path:
        return ""
    normalized = path.replace("\\", "/").lstrip("/")
    return f"/{normalized}"


def build_response(schema, screenshot: Screenshot):
    response = schema.from_orm(screenshot)
    response.image_url = build_screenshot_url(response.image_url)
    return response


@router.post("/upload", response_model=ScreenshotUploadResponse)
async def upload_screenshot(
    vehicle_id: int = Form(...),
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    logger.info(f"=== SCREENSHOT UPLOAD START ===")
    logger.info(f"Vehicle ID: {vehicle_id}, User ID: {user_id}, Filename: {file.filename}")
    
    vehicle = (
        db.query(Vehicle)
        .filter(Vehicle.id == vehicle_id, Vehicle.user_id == user_id)
        .first()
    )
    if not vehicle:
        logger.error(f"Vehicle {vehicle_id} not found for user {user_id}")
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    logger.info("Vehicle validated, reading file bytes...")
    # Read file bytes
    file_bytes = await file.read()
    logger.info(f"File read complete: {len(file_bytes)} bytes")
    filename = f"{vehicle_id}_{file.filename}"
    file_path = UPLOAD_DIR / filename
    
    # Save file to disk
    logger.info(f"Saving file to: {file_path}")
    with open(file_path, "wb") as buffer:
        buffer.write(file_bytes)
    logger.info("File saved successfully")
    
    # Create screenshot record
    screenshot = Screenshot(
        vehicle_id=vehicle_id,
        image_url=str(file_path),
    )
    db.add(screenshot)
    db.commit()
    db.refresh(screenshot)
    logger.info(f"Screenshot record created with ID: {screenshot.id}")
    
    # Extract dashboard data from image
    logger.info("Starting OCR extraction...")
    try:
        extraction_result = extractor.process(file_bytes, filename)
        logger.info(f"Extraction result: {extraction_result}")
        
        if extraction_result and extraction_result.get("data"):
            data = extraction_result["data"]
            screenshot.extracted_km = data.get("odo_km")
            screenshot.battery_percent = data.get("battery_percent")
            screenshot.range_km = data.get("range_km")
            screenshot.lock_status = data.get("lock_status")
            logger.info(f"Extracted data - ODO: {screenshot.extracted_km}, Battery: {screenshot.battery_percent}%, Range: {screenshot.range_km}, Lock: {screenshot.lock_status}")
            db.commit()
            db.refresh(screenshot)
            logger.info("Extraction data saved to database")
        else:
            logger.warning(f"No extraction data returned or missing 'data' key")
    except Exception as e:
        logger.error(f"OCR Extraction error: {str(e)}", exc_info=True)
    
    logger.info(f"=== SCREENSHOT UPLOAD COMPLETE ===")
    return build_response(ScreenshotUploadResponse, screenshot)


@router.get("/{vehicle_id}", response_model=list[ScreenshotListResponse])
def list_screenshots(
    vehicle_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    vehicle = (
        db.query(Vehicle)
        .filter(Vehicle.id == vehicle_id, Vehicle.user_id == user_id)
        .first()
    )
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    screenshots = (
        db.query(Screenshot)
        .filter(Screenshot.vehicle_id == vehicle_id)
        .order_by(Screenshot.uploaded_at.desc())
        .all()
    )
    return [build_response(ScreenshotListResponse, ss) for ss in screenshots]


@router.get("/{vehicle_id}/{screenshot_id}", response_model=ScreenshotDetailResponse)
def get_screenshot(
    vehicle_id: int,
    screenshot_id: int,
    user_id: int = Depends(get_current_user_id_dep),
    db: Session = Depends(get_db),
):
    screenshot = (
        db.query(Screenshot)
        .filter(Screenshot.id == screenshot_id, Screenshot.vehicle_id == vehicle_id)
        .first()
    )
    if not screenshot:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    return build_response(ScreenshotDetailResponse, screenshot)
