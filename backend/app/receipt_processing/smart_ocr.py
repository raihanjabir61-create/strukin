"""Implementasi SmartLocalOCRProvider (auto-hybrid RapidOCR -> Tesseract) (Materi 2)."""

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.rapid_ocr import RapidOCRProvider
from app.receipt_processing.tesseract_ocr import TesseractOCRProvider


class SmartLocalOCRProvider(IOCRProvider):
    """Menggabungkan OCR lokal terbaik: RapidOCR (berbasis ONNX) dengan cadangan Tesseract."""

    def __init__(
        self,
        primary: IOCRProvider | None = None,
        secondary: IOCRProvider | None = None,
    ) -> None:
        self._primary = primary or RapidOCRProvider()
        self._secondary = secondary or TesseractOCRProvider()

    @property
    def provider_name(self) -> str:
        return "smart_local"

    def extract_text(self, image_path: str) -> str:
        errors: list[str] = []

        for provider in (self._primary, self._secondary):
            try:
                text = provider.extract_text(image_path).strip()
                if len(text) >= 10:
                    return text
            except TransientServiceError as exc:
                errors.append(f"{provider.provider_name}: {exc}")

        raise TransientServiceError(
            "Seluruh OCR lokal gagal membaca teks struk (" + "; ".join(errors) + ")"
        )
