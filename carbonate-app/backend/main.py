import os
import logging
from pathlib import Path

# Set environment variables BEFORE importing paddle/paddleocr
os.environ["PADDLE_DISABLE_FAST_MATH"] = "1"
os.environ["PADDLE_SKIP_PROVIDER_INIT"] = "1"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import vehicles, wallets, credits, auth, screenshots, admin, registrations, extractor
from app.core.config import settings
from app.db.database import engine, Base

# Configure logging to show INFO messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Carbonate API",
    description="Multi-vehicle EV charging credits system",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(vehicles.router)
app.include_router(wallets.router)
app.include_router(credits.router)
app.include_router(auth.router)
app.include_router(screenshots.router)
app.include_router(admin.router)
app.include_router(registrations.router)
app.include_router(extractor.router)

upload_mount_path = Path(settings.UPLOAD_DIR).parent
app.mount("/uploads", StaticFiles(directory=str(upload_mount_path)), name="uploads")


@app.get("/")
async def root():
    """API health check"""
    return {"message": "Carbonate API is running", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
