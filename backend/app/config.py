"""Konfigurasi aplikasi StrukIn menggunakan python-dotenv.

Membaca environment variable dari file .env tanpa mengekspos nilai rahasia
seperti SECRET_TOKEN ke log maupun output aplikasi (Materi 3).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Muat .env dari root proyek atau folder saat ini
ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    """Konfigurasi terpusat untuk aplikasi FastAPI StrukIn."""

    APP_NAME: str = "StrukIn API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = os.getenv("APP_ENV", "development")

    # Rahasia keamanan (tidak boleh dicetak ke log/response)
    SECRET_TOKEN: str = os.getenv("SECRET_TOKEN", "dev-only-secret-token")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))

    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if origin.strip()
    ]

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/strukin_db",
    )

    OCR_PROVIDER: str = os.getenv("OCR_PROVIDER", "mock")
    EXTRACTOR_PROVIDER: str = os.getenv("EXTRACTOR_PROVIDER", "rule")
    TESSERACT_CMD: str = os.getenv(
        "TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    UPLOAD_DIR: Path = ROOT_DIR / os.getenv("UPLOAD_DIR", "storage/receipts")
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "5"))
    LOG_DIR: Path = ROOT_DIR / os.getenv("LOG_DIR", "logs")

    def reload(self) -> None:
        """Memuat ulang variabel .env agar perubahan konfigurasi OCR langsung berlaku."""
        load_dotenv(dotenv_path=ENV_PATH, override=True)
        self.OCR_PROVIDER = os.getenv("OCR_PROVIDER", self.OCR_PROVIDER)
        self.EXTRACTOR_PROVIDER = os.getenv("EXTRACTOR_PROVIDER", self.EXTRACTOR_PROVIDER)
        self.TESSERACT_CMD = os.getenv("TESSERACT_CMD", self.TESSERACT_CMD)
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", self.GEMINI_API_KEY)
        self.GEMINI_MODEL = os.getenv("GEMINI_MODEL", self.GEMINI_MODEL)


settings = Settings()
