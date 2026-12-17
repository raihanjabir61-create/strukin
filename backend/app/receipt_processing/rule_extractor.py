"""Implementasi RuleBasedReceiptExtractor dan MockReceiptExtractor (Materi 2)."""

import re
from datetime import date
from decimal import Decimal

from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor


class RuleBasedReceiptExtractor(IReceiptExtractor):
    """Extractor lokal berbasis regex/heuristik agar berjalan tanpa API key berbayar."""

    @property
    def extractor_name(self) -> str:
        return "rule_based"

    def extract_data(self, ocr_text: str) -> dict:
        lines = [line.strip() for line in ocr_text.splitlines() if line.strip()]
        store_name = lines[0] if lines else "Toko Tidak Diketahui"

        date_match = re.search(r"(\d{4}-\d{2}-\d{2})", ocr_text)
        tx_date = date_match.group(1) if date_match else date.today().isoformat()

        items: list[dict] = []
        # Pola sederhana: "<nama> <qty> x <harga> = <subtotal>" atau "<nama> <harga>"
        item_pattern = re.compile(r"^(.+?)\s+(\d+)\s*[xX*]\s*(\d+(?:\.\d+)?)\s*=?\s*(\d+(?:\.\d+)?)?$")

        for line in lines[1:]:
            lower = line.lower()
            if lower.startswith("total") or lower.startswith("tanggal"):
                continue
            match = item_pattern.match(line)
            if match:
                name = match.group(1).strip()
                qty = Decimal(match.group(2))
                unit_price = Decimal(match.group(3))
                subtotal = qty * unit_price
                items.append(
                    {
                        "item_name": name,
                        "quantity": float(qty),
                        "unit_price": str(unit_price.quantize(Decimal("0.01"))),
                        "subtotal": str(subtotal.quantize(Decimal("0.01"))),
                        "suggested_category": self._guess_category(name),
                    }
                )

        if not items:
            items.append(
                {
                    "item_name": "Item Struk (Periksa Manual)",
                    "quantity": 1,
                    "unit_price": "0.00",
                    "subtotal": "0.00",
                    "suggested_category": "Lainnya",
                }
            )

        computed_total = sum(Decimal(item["subtotal"]) for item in items)
        warnings: list[str] = []
        if not date_match:
            warnings.append("Tanggal struk tidak terdeteksi jelas; menggunakan tanggal hari ini.")

        return {
            "store_name": store_name[:150],
            "transaction_date": tx_date,
            "items": items,
            "total_amount": str(computed_total.quantize(Decimal("0.01"))),
            "needs_user_review": True,
            "warnings": warnings,
        }

    @staticmethod
    def _guess_category(item_name: str) -> str:
        lower = item_name.lower()
        if any(k in lower for k in ["air", "roti", "kopi", "teh", "nasi", "mie", "susu"]):
            return "Makanan dan Minuman"
        if any(k in lower for k in ["sabun", "deterjen", "tisu", "pel"]):
            return "Kebutuhan Rumah Tangga"
        if any(k in lower for k in ["obat", "vitamin", "masker"]):
            return "Kesehatan"
        if any(k in lower for k in ["bensin", "bbm", "parkir", "tol"]):
            return "Transportasi"
        return "Lainnya"


class MockReceiptExtractor(IReceiptExtractor):
    """Extractor mock untuk pengujian unit atau fallback."""

    @property
    def extractor_name(self) -> str:
        return "mock"

    def extract_data(self, ocr_text: str) -> dict:
        return {
            "store_name": "Toko Simulasi (Fallback)",
            "transaction_date": date.today().isoformat(),
            "items": [
                {
                    "item_name": "Item Simulasi",
                    "quantity": 1,
                    "unit_price": "10000.00",
                    "subtotal": "10000.00",
                    "suggested_category": "Lainnya",
                }
            ],
            "total_amount": "10000.00",
            "needs_user_review": True,
            "warnings": ["Hasil berasal dari fallback/mock. Mohon periksa dan koreksi manual."],
        }
