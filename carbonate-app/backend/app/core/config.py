from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── PostgreSQL ─────────────────────────────────────────────────────────────
    POSTGRES_USER: str = "carbonate_user"
    POSTGRES_PASSWORD: str = "carbonate_pass"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "carbonate_db"
    GOOGLE_API_KEY: Optional[str] = None
    GOOGLE_GENAI_MODEL: str = "gemini-2.5-flash"

    @property
    def DATABASE_URL(self) -> str:
        # psycopg2 driver for synchronous SQLAlchemy
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ── JWT ───────────────────────────────────────────────────────────────────
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_super_secret_key_1234567890"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # ── File Storage ──────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "uploads/screenshots"
    MAX_FILE_SIZE_MB: int = 10

    # ── App ───────────────────────────────────────────────────────────────────
    APP_NAME: str = "Carbonate API"
    DEBUG: bool = True

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, value):
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "prod", "production", "false", "0", "no", "off"}:
                return False
            if normalized in {"debug", "dev", "development", "true", "1", "yes", "on"}:
                return True
        return value

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
