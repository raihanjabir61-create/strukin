"""Implementasi TesseractOCRProvider dengan pelurusan perspektif & normalisasi OpenCV (Materi 2)."""

import pytesseract

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings
from app.receipt_processing.image_preprocessor import (
    detect_and_warp_receipt,
    load_oriented_rgb,
    normalize_for_tesseract,
)


class TesseractOCRProvider(IOCRProvider):
    """Provider OCR nyata menggunakan Tesseract lokal dengan preprocessing OpenCV."""

    def __init__(self, tesseract_cmd: str | None = None) -> None:
        cmd = tesseract_cmd or settings.TESSERACT_CMD
        if cmd:
            pytesseract.pytesseract.tesseract_cmd = cmd

    @property
    def provider_name(self) -> str:
        return "tesseract"

    def extract_text(self, image_path: str) -> str:
        try:
            rgb = load_oriented_rgb(image_path)
            warped = detect_and_warp_receipt(rgb)
            processed = normalize_for_tesseract(warped)

            text = pytesseract.image_to_string(processed, config="--oem 3 --psm 6").strip()
            if len(text) < 20:
                alt_text = pytesseract.image_to_string(processed, config="--oem 3 --psm 4").strip()
                if len(alt_text) > len(text):
                    text = alt_text
            return text
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
