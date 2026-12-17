"""Implementasi RapidOCRProvider (PaddleOCR ONNX lokal) untuk foto struk (Materi 2 - OCP)."""

import numpy as np
from PIL import Image, ImageOps

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider


class RapidOCRProvider(IOCRProvider):
    """Provider OCR lokal berbasis deep learning (RapidOCR / PaddleOCR ONNX)."""

    def __init__(self) -> None:
        self._engine = None

    @property
    def provider_name(self) -> str:
        return "rapidocr"

    def _get_engine(self):
        if self._engine is None:
            from rapidocr_onnxruntime import RapidOCR

            self._engine = RapidOCR()
        return self._engine

    def extract_text(self, image_path: str) -> str:
        try:
            with Image.open(image_path) as img:
                oriented = ImageOps.exif_transpose(img).convert("RGB")
                img_np = np.array(oriented)

            engine = self._get_engine()
            result, _ = engine(img_np)
            if not result:
                return ""

            # Susun kotak teks berdasarkan posisi vertikal (Y) lalu horizontal (X)
            items = []
            for box, text, _score in result:
                ys = [pt[1] for pt in box]
                xs = [pt[0] for pt in box]
                y_center = sum(ys) / len(ys)
                x_left = min(xs)
                height = max(ys) - min(ys)
                items.append((y_center, x_left, height, text.strip()))

            items.sort(key=lambda item: (item[0], item[1]))

            lines: list[list[tuple[float, str]]] = []
            current_y: float | None = None
            current_tol: float = 15.0

            for y_center, x_left, height, text in items:
                if not text:
                    continue
                if current_y is None or abs(y_center - current_y) > current_tol:
                    lines.append([(x_left, text)])
                    current_y = y_center
                    current_tol = max(12.0, height * 0.6)
                else:
                    lines[-1].append((x_left, text))

            formatted_lines = [
                " ".join(t for _, t in sorted(line, key=lambda pair: pair[0]))
                for line in lines
            ]
            return "\n".join(formatted_lines).strip()
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan RapidOCR: {exc}") from exc
