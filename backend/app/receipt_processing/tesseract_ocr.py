"""Implementasi TesseractOCRProvider dengan normalisasi pencahayaan OpenCV (Materi 2)."""

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings


class TesseractOCRProvider(IOCRProvider):
    """Provider OCR nyata menggunakan Tesseract lokal dengan normalisasi background OpenCV."""

    def __init__(self, tesseract_cmd: str | None = None) -> None:
        cmd = tesseract_cmd or settings.TESSERACT_CMD
        if cmd:
            pytesseract.pytesseract.tesseract_cmd = cmd

    @property
    def provider_name(self) -> str:
        return "tesseract"

    @staticmethod
    def _preprocess_for_receipt(image_path: str) -> np.ndarray:
        with Image.open(image_path) as img:
            gray = ImageOps.exif_transpose(img).convert("L")
            arr = np.array(gray)

        # 1. Pastikan resolusi cukup besar agar karakter struk terbaca jelas
        _, w = arr.shape
        if w < 1600:
            scale = 1600.0 / w
            arr = cv2.resize(arr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        # 2. Normalisasi pencahayaan (divide by blurred background) tanpa memutus garis huruf tipis
        bg = cv2.GaussianBlur(arr, (55, 55), 0)
        norm = cv2.divide(arr, bg, scale=255)
        norm = cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)
        return norm

    def extract_text(self, image_path: str) -> str:
        try:
            processed = self._preprocess_for_receipt(image_path)
            text = pytesseract.image_to_string(processed, config="--oem 3 --psm 6")
            return text.strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
