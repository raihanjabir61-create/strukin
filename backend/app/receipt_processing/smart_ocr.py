"""Implementasi SmartLocalOCRProvider (auto-hybrid RapidOCR + Tesseract dengan quality scoring)."""

import re
from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.rapid_ocr import RapidOCRProvider
from app.receipt_processing.tesseract_ocr import TesseractOCRProvider


def _score_ocr_quality(text: str) -> int:
    """Menilai kelengkapan hasil OCR secara heuristik (baris, angka harga, kata kunci total)."""
    if not text or len(text.strip()) < 10:
        return 0
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    price_hits = len(re.findall(r"\d{1,3}(?:[.,]\d{3})+|\d{4,}", text))
    has_total = 15 if re.search(r"\b(?:total|subtotal|amount|bayar|tunai)\b", text, re.IGNORECASE) else 0
    return len(lines) * 2 + price_hits * 3 + has_total


class SmartLocalOCRProvider(IOCRProvider):
    """Menggabungkan OCR lokal terbaik: RapidOCR (ONNX) dengan evaluasi kualitas & cadangan Tesseract."""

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
        best_text = ""
        best_score = 0

        try:
            primary_text = self._primary.extract_text(image_path).strip()
            primary_score = _score_ocr_quality(primary_text)
            if primary_score >= 25:
                return primary_text
            best_text = primary_text
            best_score = primary_score
        except TransientServiceError as exc:
            errors.append(f"{self._primary.provider_name}: {exc}")

        try:
            secondary_text = self._secondary.extract_text(image_path).strip()
            secondary_score = _score_ocr_quality(secondary_text)
            if secondary_score > best_score:
                best_text = secondary_text
                best_score = secondary_score
        except TransientServiceError as exc:
            errors.append(f"{self._secondary.provider_name}: {exc}")

        if best_text and len(best_text) >= 10:
            return best_text

        raise TransientServiceError(
            "Seluruh OCR lokal gagal membaca teks struk (" + "; ".join(errors) + ")"
        )
