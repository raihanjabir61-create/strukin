"""Implementasi TesseractOCRProvider dengan preprocessing gambar untuk struk (Materi 2)."""

import pytesseract
from PIL import Image, ImageOps

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings


class TesseractOCRProvider(IOCRProvider):
    """Provider OCR nyata menggunakan Tesseract lokal dengan preprocessing Pillow."""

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
                # Perbaiki orientasi EXIF dari kamera HP, ubah ke grayscale & tingkatkan kontras
                processed = ImageOps.exif_transpose(img)
                processed = ImageOps.grayscale(processed)
                processed = ImageOps.autocontrast(processed, cutoff=1)

                # Perbesar gambar kecil agar karakter struk lebih terbaca
                width, height = processed.size
                if width < 1000:
                    scale = 2
                    processed = processed.resize((width * scale, height * scale), Image.Resampling.LANCZOS)

                text = pytesseract.image_to_string(processed, config="--oem 3 --psm 6")
                return text.strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan Tesseract OCR: {exc}") from exc
