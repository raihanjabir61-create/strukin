"""Interface abstraksi untuk AI Receipt Extractor (Materi 2 - ISP & DIP)."""

from abc import ABC, abstractmethod


class IReceiptExtractor(ABC):
    """Kontrak abstrak untuk menyusun teks OCR menjadi struktur data transaksi."""

    @property
    @abstractmethod
    def extractor_name(self) -> str:
        """Nama extractor (misal 'rule_based' atau 'mock')."""

    @abstractmethod
    def extract_data(self, ocr_text: str) -> dict:
        """Mengekstraksi store_name, transaction_date, items, dan total_amount."""
