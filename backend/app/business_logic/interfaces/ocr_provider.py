"""Interface abstraksi untuk OCR Provider (Materi 2 - ISP & DIP)."""

from abc import ABC, abstractmethod


class IOCRProvider(ABC):
    """Kontrak abstrak untuk membaca teks mentah dari file gambar struk."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Nama provider OCR (misal 'tesseract' atau 'mock')."""

    @abstractmethod
    def extract_text(self, image_path: str) -> str:
        """Membaca teks dari file gambar pada path tertentu."""
