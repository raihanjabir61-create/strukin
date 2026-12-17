"""Utilitas preprocessing gambar struk berbasis OpenCV (crop & pelurusan perspektif)."""

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps


def load_oriented_rgb(image_path: str | Path) -> np.ndarray:
    """Membaca gambar dengan koreksi orientasi EXIF kamera HP dalam format RGB."""
    with Image.open(image_path) as img:
        oriented = ImageOps.exif_transpose(img).convert("RGB")
        return np.array(oriented)


def _order_box_points(box: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Mengurutkan 4 titik sudut kotak: top-left, top-right, bottom-right, bottom-left."""
    s = box.sum(axis=1)
    diff = np.diff(box, axis=1)
    tl = box[np.argmin(s)]
    br = box[np.argmax(s)]
    tr = box[np.argmin(diff)]
    bl = box[np.argmax(diff)]
    return tl, tr, br, bl


def detect_and_warp_receipt(rgb: np.ndarray) -> np.ndarray:
    """Mendeteksi area kertas struk dan meluruskan perspektifnya agar baris sejajar.

    Jika kertas sudah memenuhi hampir seluruh frame (>92%) atau tidak terdeteksi jelas,
    mengembalikan gambar RGB asli tanpa memotong teks tepi.
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    if h < 100 or w < 100:
        return rgb

    blur = cv2.GaussianBlur(gray, (21, 21), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return rgb

    largest = max(contours, key=cv2.contourArea)
    area_ratio = cv2.contourArea(largest) / float(h * w)
    if area_ratio < 0.18 or area_ratio > 0.92:
        return rgb

    rect = cv2.minAreaRect(largest)
    box = cv2.boxPoints(rect)
    tl, tr, br, bl = _order_box_points(box)

    # Beri sedikit margin agar karakter di tepi kertas (misal "1X") tidak terpotong
    pad = 12.0
    tl = np.array([max(0.0, tl[0] - pad), max(0.0, tl[1] - pad)], dtype=np.float32)
    tr = np.array([min(float(w - 1), tr[0] + pad), max(0.0, tr[1] - pad)], dtype=np.float32)
    br = np.array([min(float(w - 1), br[0] + pad), min(float(h - 1), br[1] + pad)], dtype=np.float32)
    bl = np.array([max(0.0, bl[0] - pad), min(float(h - 1), bl[1] + pad)], dtype=np.float32)

    width = int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl)))
    height = int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl)))
    if width < 100 or height < 100:
        return rgb

    src = np.array([tl, tr, br, bl], dtype=np.float32)
    dst = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(
        rgb,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return warped


def normalize_for_tesseract(rgb: np.ndarray) -> np.ndarray:
    """Menyiapkan gambar grayscale dengan pencahayaan merata untuk Tesseract OCR."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    _, w = gray.shape
    if w < 1600:
        scale = 1600.0 / float(w)
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    bg = cv2.GaussianBlur(gray, (65, 65), 0)
    norm = cv2.divide(gray, bg, scale=255)
    return cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)
