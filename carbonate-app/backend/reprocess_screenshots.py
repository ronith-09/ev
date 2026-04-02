#!/usr/bin/env python3
"""
Reprocess existing screenshots with OCR extraction.
Useful for testing OCR after fixes without needing to upload new screenshots.
"""

import os
import sys
import logging
from pathlib import Path

# Set environment variables BEFORE importing paddle/paddleocr
os.environ["PADDLE_DISABLE_FAST_MATH"] = "1"
os.environ["PADDLE_SKIP_PROVIDER_INIT"] = "1"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.services.extractor_service import NexonExtractor

# Import all models to register them
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.screenshot import Screenshot
from app.models.wallet import Wallet
from app.models.credit_history import CreditHistory
from app.models.registration import VehicleRegistration
from app.models.admin_action import AdminAction
from app.models.payout import Payout


def reprocess_screenshots():
    """Reprocess all screenshots in database with fixed OCR."""
    db: Session = SessionLocal()
    extractor = NexonExtractor()
    
    try:
        # Get all screenshots
        screenshots = db.query(Screenshot).all()
        logger.info(f"Found {len(screenshots)} screenshots to reprocess")
        
        if not screenshots:
            logger.info("No screenshots to process")
            return
        
        processed_count = 0
        error_count = 0
        
        for screenshot in screenshots:
            try:
                image_path = Path(screenshot.image_url)
                
                if not image_path.exists():
                    logger.warning(f"Screenshot {screenshot.id}: File not found at {image_path}")
                    error_count += 1
                    continue
                
                logger.info(f"\n{'='*60}")
                logger.info(f"Processing Screenshot ID {screenshot.id} (Vehicle {screenshot.vehicle_id})")
                logger.info(f"File: {image_path}")
                
                # Read file bytes
                file_bytes = image_path.read_bytes()
                
                # Extract OCR data
                extraction_result = extractor.process(file_bytes, image_path.name)
                
                if extraction_result.get("success") and extraction_result.get("data"):
                    data = extraction_result["data"]
                    
                    # Update screenshot with extracted values
                    screenshot.extracted_km = data.get("odo_km")
                    screenshot.battery_percent = data.get("battery_percent")
                    screenshot.range_km = data.get("range_km")
                    screenshot.lock_status = data.get("lock_status")
                    
                    logger.info(f"✓ Extracted - ODO: {screenshot.extracted_km}km, "
                              f"Battery: {screenshot.battery_percent}%, "
                              f"Range: {screenshot.range_km}km, "
                              f"Lock: {screenshot.lock_status}")
                    
                    db.commit()
                    processed_count += 1
                else:
                    logger.warning(f"Screenshot {screenshot.id}: No extraction data returned")
                    error_count += 1
                    
            except Exception as e:
                logger.error(f"Screenshot {screenshot.id}: Error processing - {str(e)}", exc_info=True)
                error_count += 1
                db.rollback()
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Reprocessing complete!")
        logger.info(f"Processed: {processed_count}, Errors: {error_count}")
        
    finally:
        db.close()


if __name__ == "__main__":
    reprocess_screenshots()
