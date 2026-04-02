from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User, UserRole
from app.core.security import get_password_hash, verify_password, create_access_token


class AuthService:
    """Authentication service for user and admin operations"""

    @staticmethod
    def admin_exists(db: Session) -> bool:
        """Return whether any admin account already exists."""
        return db.query(User).filter(User.role == UserRole.admin).first() is not None
    
    @staticmethod
    def register_user(db: Session, username: str, password: str, email: str = None) -> User:
        """Register a new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
        
        # Create new user
        hashed_password = get_password_hash(password)
        new_user = User(
            username=username,
            password_hash=hashed_password,
            role=UserRole.user
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    
    @staticmethod
    def register_admin(db: Session, username: str, password: str) -> User:
        """Register a new admin user"""
        if AuthService.admin_exists(db):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin signup is disabled because an admin account already exists"
            )

        # Check if user already exists
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
        
        # Check if password is strong enough
        if len(password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters long"
            )
        
        # Create new admin user
        hashed_password = get_password_hash(password)
        new_admin = User(
            username=username,
            password_hash=hashed_password,
            role=UserRole.admin
        )
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        return new_admin
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> User:
        """Authenticate a regular user"""
        user = db.query(User).filter(User.username == username).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        return user
    
    @staticmethod
    def authenticate_admin(db: Session, username: str, password: str) -> User:
        """Authenticate an admin user"""
        user = db.query(User).filter(
            User.username == username,
            User.role == UserRole.admin
        ).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid admin credentials"
            )
        
        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid admin credentials"
            )
        
        return user
    
    @staticmethod
    def create_token(user_id: int, username: str, role: str) -> str:
        """Create a JWT token for user"""
        token_data = {
            "user_id": user_id,
            "sub": str(user_id),
            "username": username,
            "role": role
        }
        return create_access_token(token_data)
