"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from typing import List, Any


class Settings(BaseSettings):
    """Central configuration for the Sales Insight Automator backend."""

    # --- API Keys ---
    GROQ_API_KEY: str = Field(..., description="Groq API key for LLM inference")
    RESEND_API_KEY: str = Field(..., description="Resend API key for email delivery")

    # --- CORS ---
    ALLOWED_ORIGINS: Any = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Allowed CORS origins",
    )

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: Any) -> List[str]:
        """Convert comma-separated string to list if necessary."""
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                import json

                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    # --- File Upload ---
    MAX_FILE_SIZE_MB: int = Field(default=10, description="Max upload file size in MB")

    # --- Rate Limiting ---
    RATE_LIMIT_PER_MINUTE: int = Field(
        default=15, description="Max API requests per IP per minute"
    )

    # --- Email ---
    EMAIL_FROM: str = Field(
        default="Sales Insight <onboarding@resend.dev>",
        description="Sender email address",
    )

    # --- App ---
    APP_ENV: str = Field(default="production", description="Application environment")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
