"""
Configuration module for the Telegram Bot.
Loads settings from environment variables securely.
"""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Telegram Configuration
    telegram_bot_token: str = Field(
        ...,
        description="Telegram Bot Token from @BotFather"
    )
    allowed_user_ids: List[int] = Field(
        default_factory=list,
        description="List of authorized Telegram user IDs"
    )
    
    # AI Provider Configuration
    ai_provider: str = Field(
        default="openai",
        description="AI provider: openai, anthropic, or local"
    )
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API Key"
    )
    anthropic_api_key: Optional[str] = Field(
        default=None,
        description="Anthropic API Key"
    )
    ai_model: str = Field(
        default="gpt-4-turbo",
        description="AI model to use"
    )
    ai_timeout: int = Field(
        default=60,
        description="Timeout for AI responses in seconds"
    )
    
    # GitHub Configuration
    github_pat: Optional[str] = Field(
        default=None,
        description="GitHub Personal Access Token"
    )
    github_repo: str = Field(
        default="PabloArboledai/profeonline",
        description="GitHub repository in owner/repo format"
    )
    
    # Bot Behavior
    bot_mode: str = Field(
        default="polling",
        description="Bot mode: polling or webhook"
    )
    webhook_url: Optional[str] = Field(
        default=None,
        description="Webhook URL for production"
    )
    webhook_port: int = Field(
        default=8443,
        description="Port for webhook server"
    )
    
    # Security
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    rate_limit_per_minute: int = Field(
        default=10,
        description="Rate limit per user per minute"
    )
    
    @field_validator("allowed_user_ids", mode="before")
    @classmethod
    def parse_user_ids(cls, v):
        """Parse comma-separated user IDs from environment."""
        if isinstance(v, str):
            if not v.strip():
                return []
            return [int(uid.strip()) for uid in v.split(",") if uid.strip()]
        return v if v else []
    
    @field_validator("ai_provider")
    @classmethod
    def validate_ai_provider(cls, v):
        """Validate AI provider is supported."""
        valid_providers = ["openai", "anthropic", "local"]
        if v.lower() not in valid_providers:
            raise ValueError(f"AI provider must be one of: {valid_providers}")
        return v.lower()
    
    @field_validator("bot_mode")
    @classmethod
    def validate_bot_mode(cls, v):
        """Validate bot mode is supported."""
        valid_modes = ["polling", "webhook"]
        if v.lower() not in valid_modes:
            raise ValueError(f"Bot mode must be one of: {valid_modes}")
        return v.lower()
    
    class Config:
        env_file = "config/.env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
