"""Implementasi RapidOCRProvider (PaddleOCR ONNX lokal) dengan preprocessing OpenCV (Materi 2)."""

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.image_preprocessor import (
    detect_and_warp_receipt,
    enhance_for_rapidocr,
    load_oriented_rgb,
)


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

            engine = RapidOCR()
            # Matikan angle classifier agar angka pendek seperti "999.000" tidak terbalik 180 derajat
            engine.use_angle_cls = False
            self._engine = engine
        return self._engine

    @staticmethod
    def _group_boxes_into_lines(result: list) -> str:
        """Mengelompokkan kotak teks hasil deteksi ke baris horizontal berdasarkan koordinat Y."""
        items: list[tuple[float, float, float, str]] = []
        for box, text, _score in result:
            clean_text = (text or "").strip()
            if not clean_text:
                continue
            ys = [pt[1] for pt in box]
            xs = [pt[0] for pt in box]
            y_center = sum(ys) / len(ys)
            x_left = min(xs)
            height = max(ys) - min(ys)
            items.append((y_center, x_left, height, clean_text))

        if not items:
            return ""

        items.sort(key=lambda item: (item[0], item[1]))

        lines: list[list[tuple[float, str]]] = []
        current_y: float | None = None
        current_tol: float = 14.0

        for y_center, x_left, height, text in items:
            if current_y is None or abs(y_center - current_y) > current_tol:
                lines.append([(x_left, text)])
                current_y = y_center
                current_tol = max(12.0, height * 0.75)
            else:
                lines[-1].append((x_left, text))

        formatted_lines = [
            " ".join(t for _, t in sorted(line, key=lambda pair: pair[0]))
            for line in lines
        ]
        return "\n".join(formatted_lines).strip()

    def extract_text(self, image_path: str) -> str:
        try:
            rgb = load_oriented_rgb(image_path)
            warped = detect_and_warp_receipt(rgb)
            enhanced = enhance_for_rapidocr(warped)
            engine = self._get_engine()
            result, _ = engine(enhanced)
            if not result:
                # Coba ulang pada gambar asli jika versi warped kosong
                result, _ = engine(rgb)
            if not result:
                return ""
            return self._group_boxes_into_lines(result)
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan RapidOCR: {exc}") from exc
