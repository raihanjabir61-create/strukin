"""Implementasi TesseractOCRProvider untuk membaca teks foto struk lokal (Materi 2)."""

import pytesseract
from PIL import Image

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings


class TesseractOCRProvider(IOCRProvider):
    """Provider OCR nyata menggunakan Tesseract lokal."""

    def __init__(self, tesseract_cmd: str | None = None) -> None:
        cmd = tesseract_cmd or settings.TESSERACT_CMD
        if cmd:
            pytesseract.pytesseract.tesseract_cmd = cmd

    @property
    def provider_name(self) -> str:
        return "tesseract"

    def extract_text(self, image_path: str) -> str:
        try:
            with Image.open(image_path) as img:
                text = pytesseract.image_to_string(img)
                return text.strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
