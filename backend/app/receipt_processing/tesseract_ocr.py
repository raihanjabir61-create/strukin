"""Implementasi TesseractOCRProvider dengan preprocessing OpenCV untuk foto struk (Materi 2)."""

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings


class TesseractOCRProvider(IOCRProvider):
    """Provider OCR nyata menggunakan Tesseract lokal dengan preprocessing OpenCV."""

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

        # 1. Perbesar gambar jika lebar < 1400px agar karakter struk tajam
        _, w = arr.shape
        if w < 1400:
            scale = 2.0
            arr = cv2.resize(arr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        # 2. Ratakan pencahayaan tidak merata (bayangan/lipatan kertas) dengan CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        arr = clahe.apply(arr)

        # 3. Reduksi noise halus lalu binarisasi adaptif agar teks hitam & kertas putih kontras
        blur = cv2.GaussianBlur(arr, (3, 3), 0)
        thresh = cv2.adaptiveThreshold(
            blur,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            11,
        )
        return thresh

    def extract_text(self, image_path: str) -> str:
        try:
            processed = self._preprocess_for_receipt(image_path)
            text = pytesseract.image_to_string(processed, config="--oem 3 --psm 4")
            return text.strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
