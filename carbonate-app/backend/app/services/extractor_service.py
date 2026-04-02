import os
import re
import uuid
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Tuple

import cv2
import numpy as np
from paddleocr import PaddleOCR

from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class CropConfig:
    coords: Tuple[float, float, float, float]
    scale: float
    name: str


class NexonExtractor:
    CROP_CONFIGS = {
        "odo": CropConfig((0.04, 0.35, 0.96, 0.50), 3.0, "odo"),        # Moved higher (35-50%)
        "status": CropConfig((0.04, 0.48, 0.96, 0.58), 2.5, "status"),  # Adjusted
        "charge": CropConfig((0.04, 0.55, 0.96, 0.70), 2.5, "charge"),  # Adjusted
        "sync": CropConfig((0.04, 0.70, 0.96, 0.85), 2.3, "sync"),      # Adjusted
    }

    def __init__(self) -> None:
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.debug_dir = Path("debug_crops")
        self.debug_dir.mkdir(parents=True, exist_ok=True)
        # Initialize OCR with v2.7 compatible settings
        self.ocr = PaddleOCR(use_angle_cls=True, lang="en", use_space_char=True)

    @staticmethod
    def load_image(file_bytes: bytes) -> Any:
        array = np.frombuffer(file_bytes, dtype=np.uint8)
        image = cv2.imdecode(array, cv2.IMREAD_COLOR)
        return image

    def save_upload(self, file_bytes: bytes, original_name: str) -> str:
        unique_name = f"{uuid.uuid4().hex}_{Path(original_name).name}"
        path = self.upload_dir / unique_name
        path.write_bytes(file_bytes)
        return str(path)

    @staticmethod
    def crop_by_ratio(img: Any, x1: float, y1: float, x2: float, y2: float) -> Any:
        h, w = img.shape[:2]
        left = max(0, int(x1 * w))
        top = max(0, int(y1 * h))
        right = min(w, int(x2 * w))
        bottom = min(h, int(y2 * h))
        return img[top:bottom, left:right]

    @staticmethod
    def preprocess_crop(crop: Any, scale: float) -> Any:
        h, w = crop.shape[:2]
        target = (max(1, int(w * scale)), max(1, int(h * scale)))
        resized = cv2.resize(crop, target, interpolation=cv2.INTER_CUBIC)
        
        # Simple contrast enhancement
        lab = cv2.cvtColor(resized, cv2.COLOR_BGR2LAB)
        l_channel = lab[:,:,0]
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_channel = clahe.apply(l_channel)
        lab[:,:,0] = l_channel
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        return enhanced

    def run_ocr(self, image: Any) -> str:
        result = self.ocr.ocr(image)
        lines = []
        
        if result is None or len(result) == 0:
            return ""
        
        for line in result:
            if line is None:
                continue
            for inner in line:
                try:
                    # PaddleOCR returns: [bbox, [text, confidence]]
                    if isinstance(inner, (list, tuple)) and len(inner) >= 2:
                        text_data = inner[1]
                        if isinstance(text_data, (list, tuple)) and len(text_data) > 0:
                            text = str(text_data[0]).strip()
                            if text:
                                lines.append(text)
                except (IndexError, TypeError, ValueError) as e:
                    logger.debug(f"Error parsing OCR result: {e}, inner={inner}")
                    continue
        
        return " ".join(lines)

    def extract_odo(self, text: str) -> Any:
        """Extract odometer reading from OCR text."""
        if not text or len(text.strip()) == 0:
            return None

        lowered = text.lower()
        normalized = lowered.replace("i", "1").replace("l", "1")

        # Prefer digits that appear right after the ODO label.
        odo_match = re.search(r"odo\b(?P<section>.*?)(?:km\b|$)", normalized)
        if odo_match:
            odo_section = odo_match.group("section")
            digits = "".join(re.findall(r"\d+", odo_section))
            if digits:
                value = int(digits.lstrip("0") or "0")
                if 0 < value <= 1000000:
                    logger.info(f"Extract ODO (odo section): {value} km")
                    return value

        # Fallback: choose a km value from the OCR text, preferring longer readings.
        km_candidates = re.findall(r"(\d[\d\s]{2,10})\s*km\b", normalized)
        cleaned_candidates = []
        for candidate in km_candidates:
            digits = re.sub(r"\D", "", candidate)
            if len(digits) >= 3:
                cleaned_candidates.append(digits)
        for digits in sorted(cleaned_candidates, key=len, reverse=True):
            value = int(digits.lstrip("0") or "0")
            if 0 < value <= 1000000:
                logger.info(f"Extract ODO (km fallback): {value} km")
                return value

        # Final fallback: prefer the longest standalone digit sequence in the crop.
        digit_sequences = re.findall(r"\d+", normalized)
        for digits in sorted(digit_sequences, key=len, reverse=True):
            value = int(digits.lstrip("0") or "0")
            if 100 <= value <= 1000000:
                logger.info(f"Extract ODO (digit fallback): {value} km")
                return value

        logger.info(f"Could not extract ODO from: {text}")
        return None

    def extract_charge(self, text: str) -> Tuple[Any, Any]:
        """Extract range and battery percentage."""
        if not text or len(text.strip()) == 0:
            return None, None
        
        text_clean = text.lower()
        
        # Extract range (first number followed by "km")
        range_match = re.search(r"(\d{2,4})\s*km", text_clean)
        rng = int(range_match.group(1)) if range_match else None
        
        # Extract battery percentage (number followed by "%")
        battery_match = re.search(r"(\d{1,3})\s*%", text_clean)
        battery = int(battery_match.group(1)) if battery_match else None
        
        # Validate battery percentage
        if battery and (battery < 0 or battery > 100):
            battery = None
        
        logger.info(f"Extract charge - range: {rng} km, battery: {battery}%")
        return rng, battery

    def extract_status(self, text: str) -> Any:
        """Extract vehicle lock status."""
        if not text or len(text.strip()) == 0:
            return None
        
        lowered = text.lower()
        for option in ("locked", "unlocked", "connecting", "lock"):
            if option in lowered:
                logger.info(f"Extract status: {option}")
                return option
        
        logger.info(f"Could not extract status from: {text}")
        return None

    def extract_last_synced(self, text: str) -> Any:
        """Extract last sync timestamp."""
        if not text or len(text.strip()) == 0:
            return None
        
        # Pattern: DD/MM/YYYY HH:MM
        match = re.search(r"(\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2})", text)
        if match:
            logger.info(f"Extract sync: {match.group(1)}")
            return match.group(1)
        
        logger.info(f"Could not extract sync from: {text}")
        return None
        return match.group(1) if match else None

    def crop_regions(self, image: Any) -> Dict[str, Any]:
        crops = {}
        for key, cfg in self.CROP_CONFIGS.items():
            crop = self.crop_by_ratio(image, *cfg.coords)
            preprocessed = self.preprocess_crop(crop, cfg.scale)
            crops[key] = (preprocessed, crop)
        return crops

    def build_response(self, ocr_texts: Dict[str, str], saved_image: str, crop_paths: Dict[str, str]) -> Dict[str, Any]:
        odo = self.extract_odo(ocr_texts.get("odo", ""))
        range_km, battery_percent = self.extract_charge(ocr_texts.get("charge", ""))
        lock_status = self.extract_status(ocr_texts.get("status", ""))
        last_synced = self.extract_last_synced(ocr_texts.get("sync", ""))
        if battery_percent is not None and not (0 <= battery_percent <= 100):
            battery_percent = None
        if range_km is not None and range_km <= 0:
            range_km = None
        if odo is not None and odo <= 0:
            odo = None
        return {
            "success": True,
            "data": {
                "odo_km": odo,
                "battery_percent": battery_percent,
                "range_km": range_km,
                "lock_status": lock_status,
                "last_synced": last_synced,
            },
            "debug_info": {
                "saved_image_path": saved_image,
                "crop_paths": crop_paths,
                "ocr_text": ocr_texts,
            },
        }

    def save_debug_crop(self, crop: Any, name: str, identifier: str) -> str:
        filename = f"{name}_{identifier}.png"
        path = self.debug_dir / filename
        cv2.imwrite(str(path), crop)
        return str(path)

    def process(self, file_bytes: bytes, original_name: str) -> Dict[str, Any]:
        image = self.load_image(file_bytes)
        saved = self.save_upload(file_bytes, original_name)
        crops = self.crop_regions(image)
        ocr_texts = {}
        crop_paths = {}
        identifier = uuid.uuid4().hex[:8]
        
        for name, (processed, raw_crop) in crops.items():
            text = self.run_ocr(processed)
            ocr_texts[name] = text
            crop_paths[name] = self.save_debug_crop(raw_crop, name, identifier)
            logger.info(f"OCR [{name}]: {text}")
        
        logger.info(f"All OCR texts: {ocr_texts}")
        return self.build_response(ocr_texts, saved, crop_paths)
