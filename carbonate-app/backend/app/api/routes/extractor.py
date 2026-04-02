from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette.status import HTTP_400_BAD_REQUEST

from app.services.extractor_service import NexonExtractor

router = APIRouter(prefix="", tags=["extractor"])
_extractor = NexonExtractor()


@router.post("/extract")
async def extract_dashboard(image: UploadFile = File(...)):
    """Extract EV data from a Nexon.ev screenshot."""
    try:
        if image.content_type is None or not image.content_type.startswith("image/"):
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="Only image uploads are supported",
            )
        file_bytes = await image.read()
        return _extractor.process(file_bytes, image.filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
