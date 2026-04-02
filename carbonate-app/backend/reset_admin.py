"""
reset_admin.py — Delete the admin user so you can create a new one from the frontend.

Run: python reset_admin.py
"""
import logging
from app.db.database import SessionLocal
from app.models.user import User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def reset_admin() -> None:
    """Delete the admin user from the database."""
    session = SessionLocal()
    try:
        # Find and delete the admin user
        admin = session.query(User).filter(User.username == "admin").first()
        
        if admin:
            session.delete(admin)
            session.commit()
            logger.info("✅  Admin user deleted. You can now register a new admin from the frontend.")
        else:
            logger.info("ℹ️   No admin user found in the database.")
    except Exception as e:
        session.rollback()
        logger.error(f"❌  Error deleting admin: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    reset_admin()
