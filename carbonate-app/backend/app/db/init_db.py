from pathlib import Path

from app.db.database import SessionLocal
from app.models.screenshot import Screenshot


def read_images_from_database() -> None:
    session = SessionLocal()
    try:
        screenshots = (
            session.query(Screenshot)
            .order_by(Screenshot.uploaded_at.desc())
            .all()
        )

        if not screenshots:
            print("No images found in the database.")
            return

        print(f"Found {len(screenshots)} image(s) in the database:\n")
        for screenshot in screenshots:
            image_path = Path(screenshot.image_url)
            print(f"Screenshot ID: {screenshot.id}")
            print(f"Vehicle ID: {screenshot.vehicle_id}")
            print(f"Image Path: {screenshot.image_url}")
            print(f"File Exists: {image_path.exists()}")
            print(f"Uploaded At: {screenshot.uploaded_at}")
            print(f"Extracted KM: {screenshot.extracted_km}")
            print(f"Battery %: {screenshot.battery_percent}")
            print(f"Range KM: {screenshot.range_km}")
            print(f"Lock Status: {screenshot.lock_status}")
            print("-" * 40)
    finally:
        session.close()


if __name__ == "__main__":
    read_images_from_database()
