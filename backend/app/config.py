"""Application configuration loaded from environment variables using Pydantic Settings."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Meta / Instagram Graph API
    meta_app_id: str = "17841434697950977"
    meta_app_secret: str = "mock_meta_app_secret"
    instagram_account_id: Optional[str] = "17841434697950977"
    instagram_access_token: Optional[str] = None
    instagram_redirect_uri: str = "http://localhost:8000/api/auth/instagram/callback"
    instagram_api_version: str = "v19.0"
    public_media_base_url: str = os.getenv("RENDER_EXTERNAL_URL") or "http://localhost:8000"

    @property
    def clean_public_media_base_url(self) -> str:
        """Ensure public media base URL has schema and no trailing slash."""
        base = (self.public_media_base_url or "").strip().rstrip("/")
        if not base:
            return "http://localhost:8000"
        if not base.startswith("http://") and not base.startswith("https://"):
            return f"https://{base}"
        return base

    @property
    def effective_instagram_token(self) -> str:
        """Resolve valid Instagram token from explicit setting or meta_app_secret fallback."""
        if self.instagram_access_token and not self.instagram_access_token.startswith("mock_"):
            return self.instagram_access_token
        if self.meta_app_secret and self.meta_app_secret.startswith("EAA"):
            return self.meta_app_secret
        return self.instagram_access_token or "mock_token_master"

    @property
    def effective_instagram_account_id(self) -> str:
        """Resolve valid Instagram Account ID from explicit setting or meta_app_id fallback."""
        if self.instagram_account_id and not self.instagram_account_id.startswith("mock_"):
            return self.instagram_account_id
        if self.meta_app_id and self.meta_app_id.isdigit() and len(self.meta_app_id) > 12:
            return self.meta_app_id
        return self.instagram_account_id or "17841400000000001"

    # Database & Broker (real MongoDB URI loaded from .env / Render env vars)
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "instagram_autopilot"
    redis_url: str = "redis://localhost:6379/0"

    # Security & Encryption
    encryption_key: str = "rRruxvhakdK2Rh_kmP3Uq8OtItwI7kAqcpaggm0Qo2o="
    jwt_secret: str = "super_secret_jwt_hmac_production_key_for_instagram_autopilot_2026"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24 * 7  # 7 days

    # Free-Tier AI & Stock Providers
    openrouter_api_key: Optional[str] = None
    openrouter_model: str = "nvidia/nemotron-3.5-lightning:free"
    gemini_api_key: Optional[str] = None
    gemini_api_keys: str = ""  # Comma-separated pool of Google AI Studio keys rotated automatically on quota limit
    gemini_tts_model: str = "gemini-2.5-flash-preview-tts"
    gemini_tts_voice: str = "Charon"
    voice_api_keys: str = ""  # Optional third-party TTS provider keys (e.g. vsk_...) stored safely
    tts_provider: str = "auto"  # "auto" (Gemini 2.5 Pro if GEMINI_API_KEY set, else Edge-TTS), "gemini", "edge_tts"

    # Brevo Transactional Email API (primary cloud alert transport on Render; optional SMTP fallback)
    brevo_api_key: str = ""
    brevo_sender_email: str = ""
    brevo_sender_name: str = "Python DSA Autopilot"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    alert_email_to: str = ""

    @property
    def effective_gemini_api_keys(self) -> List[str]:
        """Ordered, deduplicated pool of configured Google AI Studio Gemini API keys."""
        raw_items: List[str] = []
        if self.gemini_api_keys:
            for part in self.gemini_api_keys.replace("\n", ",").split(","):
                k = part.strip()
                if k:
                    raw_items.append(k)
        if self.gemini_api_key:
            raw_items.append(self.gemini_api_key.strip())
        seen = set()
        keys: List[str] = []
        for k in raw_items:
            if k and not k.startswith("mock_") and k not in seen:
                seen.add(k)
                keys.append(k)
        return keys
    pexels_api_key: Optional[str] = None
    pixabay_api_key: Optional[str] = None
    minimax_api_key: Optional[str] = None
    minimax_api_base: str = "https://api.minimax.io"
    zero_cost_mode: bool = True

    # WhatsApp Business Cloud API & Community (30 Days of Python)
    whatsapp_community_invite_link: str = "https://chat.whatsapp.com/REPLACE_WITH_YOUR_COMMUNITY_LINK"
    whatsapp_phone_number_id: Optional[str] = None
    whatsapp_access_token: Optional[str] = None
    meta_webhook_verify_token: str = "python30_verify_token"
    enable_comment_dm_polling: bool = False  # Set true after granting instagram_manage_messages
    enable_render_in_cloud_cron: bool = False  # Heavy 30fps rendering runs in GitHub Actions (7 GB RAM)
    python30_publish_time_ist: str = "19:00"
    python30_require_approval: bool = True

    # Operational Schedule & Content Niche
    timezone: str = "Asia/Kolkata"
    slot1_time: str = "07:00"
    slot2_time: str = "18:00"
    daily_reel_limit: int = 2
    media_storage_dir: str = "./media_storage"
    enable_internal_scheduler: bool = False
    niche: str = "General / New Concept"
    custom_content_prompt: str = ""
    target_audience: str = "General Audience"
    preferred_format: str = "auto"
    default_duration_sec: int = 45

    @property
    def storage_path(self) -> Path:
        p = Path(self.media_storage_dir).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def temp_path(self) -> Path:
        p = self.storage_path / "temp"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def reels_output_path(self) -> Path:
        p = self.storage_path / "reels"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def audio_output_path(self) -> Path:
        p = self.storage_path / "audio"
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
