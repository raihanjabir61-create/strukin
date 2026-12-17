"""Implementasi TesseractOCRProvider dengan auto-crop kertas & normalisasi OpenCV (Materi 2)."""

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
    def _crop_receipt_paper(gray: np.ndarray) -> np.ndarray:
        """Memotong area kertas struk putih agar background meja tidak mengganggu OCR."""
        h, w = gray.shape
        blur_bg = cv2.GaussianBlur(gray, (21, 21), 0)
        _, mask = cv2.threshold(blur_bg, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest) > 0.25 * h * w:
                x, y, cw, ch = cv2.boundingRect(largest)
                pad = 10
                return gray[max(0, y - pad) : min(h, y + ch + pad), max(0, x - pad) : min(w, x + cw + pad)]
        return gray

    @classmethod
    def _preprocess_for_receipt(cls, image_path: str) -> np.ndarray:
        with Image.open(image_path) as img:
            gray = np.array(ImageOps.exif_transpose(img).convert("L"))

        # 1. Auto-crop area kertas struk dari background
        gray = cls._crop_receipt_paper(gray)

        # 2. Pastikan resolusi cukup besar agar karakter struk terbaca jelas
        _, w = gray.shape
        if w < 1600:
            scale = 1600.0 / w
            gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        # 3. Normalisasi pencahayaan (divide by blurred background) tanpa memutus garis huruf tipis
        bg = cv2.GaussianBlur(gray, (55, 55), 0)
        norm = cv2.divide(gray, bg, scale=255)
        norm = cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)
        return norm

    def extract_text(self, image_path: str) -> str:
        try:
            processed = self._preprocess_for_receipt(image_path)
            text = pytesseract.image_to_string(processed, config="--oem 3 --psm 6")
            return text.strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
