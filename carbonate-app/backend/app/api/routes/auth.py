from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user as get_current_user_dep, get_db
from app.schemas.auth import (
    UserRegistrationRequest,
    UserLoginRequest,
    AdminLoginRequest,
    TokenResponse,
    UserResponse
)
from app.services.auth_service import AuthService
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/admin-exists")
async def get_admin_exists(
    db: Session = Depends(get_db)
):
    """Return whether the system already has an admin account."""
    return {"admin_exists": AuthService.admin_exists(db)}


@router.post("/register", response_model=TokenResponse)
async def register_user(
    request: UserRegistrationRequest,
    db: Session = Depends(get_db)
):
    """Register a new user"""
    user = AuthService.register_user(db, request.username, request.password, request.email)
    token = AuthService.create_token(user.id, user.username, user.role)
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role
    )


@router.post("/admin-register", response_model=TokenResponse)
async def admin_register(
    request: UserRegistrationRequest,
    db: Session = Depends(get_db)
):
    """Register a new admin user"""
    user = AuthService.register_admin(db, request.username, request.password)
    token = AuthService.create_token(user.id, user.username, user.role)
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role
    )


@router.post("/login", response_model=TokenResponse)
async def login_user(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """Authenticate user and return JWT token"""
    user = AuthService.authenticate_user(db, request.username, request.password)
    token = AuthService.create_token(user.id, user.username, user.role)
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role
    )


@router.post("/admin-login", response_model=TokenResponse)
async def admin_login(
    request: AdminLoginRequest,
    db: Session = Depends(get_db)
):
    """Authenticate admin user and return JWT token"""
    user = AuthService.authenticate_admin(db, request.username, request.password)
    token = AuthService.create_token(user.id, user.username, user.role)
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    user: User = Depends(get_current_user_dep)
):
    """Get current authenticated user info"""
    return user
