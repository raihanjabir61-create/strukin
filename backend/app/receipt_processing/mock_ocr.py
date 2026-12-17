"""Implementasi MockOCRProvider untuk demonstrasi lokal & pengujian (Materi 2)."""

from pathlib import Path
from app.business_logic.interfaces.ocr_provider import IOCRProvider


class MockOCRProvider(IOCRProvider):
    """Provider OCR simulasi yang mengembalikan teks struk contoh yang konsisten."""

    @property
    def provider_name(self) -> str:
        return "mock"

    def extract_text(self, image_path: str) -> str:
        filename = Path(image_path).name
        return (
            f"MINIMARKET NUSANTARA ({filename})\n"
            "Tanggal: 2026-12-14\n"
            "Air Mineral 2 x 5000 = 10000\n"
            "Roti Tawar 1 x 15000 = 15000\n"
            "TOTAL 25000"
        )
