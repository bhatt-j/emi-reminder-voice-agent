"""Settings loaded from environment variables or a .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LiveKit
    livekit_url: str
    livekit_api_key: str
    livekit_api_secret: str

    # Groq (STT + LLM)
    groq_api_key: str
    stt_model: str = "whisper-large-v3"
    llm_model: str = "openai/gpt-oss-120b"

    # Local TTS
    tts_model: Literal["parler", "mms"] = "parler"

    # Call language (ISO code)
    language: str = "te"

    # Google Sheets; leave SHEET_ID empty to use the CSV fallback
    google_service_account_file: Path = PROJECT_ROOT / "credentials/service-account.json"
    sheet_id: str = ""
    borrowers_csv: Path = PROJECT_ROOT / "data/sample_borrowers.csv"

    # Loan to call when the call request does not name one
    loan_id: str = "LAP-GNT-0003"

    @property
    def use_sheets(self) -> bool:
        return bool(self.sheet_id) and self.google_service_account_file.exists()


@lru_cache
def get_settings() -> Settings:
    """Load settings once and reuse them."""
    return Settings()  # type: ignore[call-arg]  # values come from the environment
