"""Pengujian SmartLocalOCRProvider & image_preprocessor (OpenCV)."""

import cv2
import numpy as np
import pytest

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.image_preprocessor import detect_and_warp_receipt
from app.receipt_processing.smart_ocr import SmartLocalOCRProvider


class _StubProvider(IOCRProvider):
    def __init__(self, name: str, result: str | None = None, fail: bool = False) -> None:
        self._name = name
        self._result = result or ""
        self._fail = fail

    @property
    def provider_name(self) -> str:
        return self._name

    def extract_text(self, image_path: str) -> str:
        if self._fail:
            raise TransientServiceError(f"{self._name} error")
        return self._result


def test_smart_local_uses_primary_when_valid() -> None:
    smart = SmartLocalOCRProvider(
        primary=_StubProvider("rapidocr", "TOKO A\nAir 1 x 5000 = 5000"),
        secondary=_StubProvider("tesseract", "FALLBACK"),
    )
    assert "TOKO A" in smart.extract_text("dummy.jpg")


def test_smart_local_falls_back_to_secondary_when_primary_fails() -> None:
    smart = SmartLocalOCRProvider(
        primary=_StubProvider("rapidocr", fail=True),
        secondary=_StubProvider("tesseract", "TOKO B\nRoti 1 x 10000 = 10000"),
    )
    assert "TOKO B" in smart.extract_text("dummy.jpg")


def test_smart_local_raises_when_all_providers_fail() -> None:
    smart = SmartLocalOCRProvider(
        primary=_StubProvider("rapidocr", fail=True),
        secondary=_StubProvider("tesseract", fail=True),
    )
    with pytest.raises(TransientServiceError):
        smart.extract_text("dummy.jpg")


def test_detect_and_warp_receipt_crops_paper_from_dark_background() -> None:
    # Gambar gelap 600x800 dengan kertas putih 300x500 di tengah
    canvas = np.full((800, 600, 3), 30, dtype=np.uint8)
    cv2.rectangle(canvas, (150, 120), (450, 620), (245, 245, 245), thickness=-1)

    warped = detect_and_warp_receipt(canvas)
    h, w = warped.shape[:2]
    assert 280 <= w <= 360
    assert 480 <= h <= 560
