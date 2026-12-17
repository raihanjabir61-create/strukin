"""Implementasi RuleBasedReceiptExtractor dan MockReceiptExtractor (Materi 2)."""

from datetime import date, datetime
from decimal import Decimal
import re

from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor


def _parse_id_number(raw: str) -> Decimal:
    """Mengubah string angka format Indonesia/umum (125,000 atau 24.999.000) menjadi Decimal."""
    cleaned = raw.strip().replace("Rp", "").replace("rp", "").replace(" ", "")
    # Jika format memiliki pemisah ribuan (titik/koma diikuti 3 digit berulang)
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", cleaned):
        cleaned = cleaned.replace(".", "").replace(",", "")
    else:
        cleaned = cleaned.replace(",", "")
    return Decimal(cleaned)


class RuleBasedReceiptExtractor(IReceiptExtractor):
    """Extractor lokal berbasis regex/heuristik untuk berbagai format struk Indonesia."""

    SKIP_PREFIXES = (
        "total",
        "subtotal",
        "sub total",
        "grand total",
        "diskon",
        "discount",
        "tax",
        "ppn",
        "rounding",
        "dibayar",
        "transfer",
        "kembalian",
        "change",
        "tanggal",
        "tangga]",
        "id transaksi",
        "antrian",
        "kasir",
        "pelanggan",
        "customer",
        "status",
        "metode",
        "sn:",
        "npwp",
        "phone",
        "catatan",
        "notes",
    )

    @property
    def extractor_name(self) -> str:
        return "rule_based"

    def extract_data(self, ocr_text: str) -> dict:
        lines = [line.strip() for line in ocr_text.splitlines() if line.strip()]
        store_name = self._extract_store_name(lines)
        tx_date, date_found = self._extract_date(ocr_text)
        items = self._extract_items(lines)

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
        if not date_found:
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
    def _extract_store_name(lines: list[str]) -> str:
        for line in lines[:5]:
            # Lewati baris noise pendek hasil logo (misal "wy", "TE 9")
            if len(line) >= 4 and any(ch.isalpha() for ch in line):
                return line
        return lines[0] if lines else "Toko Tidak Diketahui"

    @staticmethod
    def _extract_date(ocr_text: str) -> tuple[str, bool]:
        iso_match = re.search(r"(\d{4}-\d{2}-\d{2})", ocr_text)
        if iso_match:
            return iso_match.group(1), True

        dmy_match = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](20\d{2})", ocr_text)
        if dmy_match:
            day, month, year = int(dmy_match.group(1)), int(dmy_match.group(2)), int(dmy_match.group(3))
            if 1 <= month <= 12 and 1 <= day <= 31:
                try:
                    return date(year, month, day).isoformat(), True
                except ValueError:
                    pass

        d_mon_y = re.search(r"(\d{1,2})[/-]([A-Za-z]{3})[/-](20\d{2})", ocr_text)
        if d_mon_y:
            try:
                parsed = datetime.strptime(d_mon_y.group(0).replace("-", "/"), "%d/%b/%Y").date()
                return parsed.isoformat(), True
            except ValueError:
                pass

        return date.today().isoformat(), False

    def _is_metadata_line(self, line: str) -> bool:
        lower = line.lower().strip()
        if any(lower.startswith(prefix) for prefix in self.SKIP_PREFIXES):
            return True
        if re.fullmatch(r"[-_=.*]+", lower):
            return True
        return False

    def _extract_items(self, lines: list[str]) -> list[dict]:
        items: list[dict] = []

        # Pola 1: Single line "<nama> <qty> x <harga> [= subtotal]"
        inline_qty_price = re.compile(
            r"^(.+?)\s+(\d+)\s*[xX*]\s*([\d.,]+)(?:\s*=?\s*([\d.,]+))?$"
        )
        # Pola 2: Baris qty x price saja (toleran spasi pada subtotal di ujung baris, misal "1 x 125,000 125 ,000")
        qty_price_only = re.compile(
            r"^(\d+)\s*[xX*]\s*([\d.,]+)(?:\s+.*)?$"
        )
        # Pola 3: Leading qty "<qty>X <nama> <harga>" (toleran noise karakter kecil di akhir baris)
        leading_qty = re.compile(
            r"^(\d+)\s*[xX]\s+(.+?)\s+([\d]{1,3}(?:[.,]\d{3})+)(?:\s+[A-Za-z'‘`]+)?$"
        )

        prev_candidate_name: str | None = None

        for idx, line in enumerate(lines):
            if idx == 0 or self._is_metadata_line(line):
                prev_candidate_name = None
                continue

            m2 = qty_price_only.match(line)
            if m2 and prev_candidate_name:
                qty = Decimal(m2.group(1))
                unit_price = _parse_id_number(m2.group(2))
                subtotal = (qty * unit_price).quantize(Decimal("0.01"))
                items.append(
                    {
                        "item_name": prev_candidate_name,
                        "quantity": float(qty),
                        "unit_price": str(unit_price.quantize(Decimal("0.01"))),
                        "subtotal": str(subtotal),
                        "suggested_category": self._guess_category(prev_candidate_name),
                    }
                )
                prev_candidate_name = None
                continue

            m3 = leading_qty.match(line)
            if m3:
                qty = Decimal(m3.group(1))
                name = m3.group(2).strip()
                line_total = _parse_id_number(m3.group(3))
                unit_price = (line_total / qty).quantize(Decimal("0.01"))
                items.append(
                    {
                        "item_name": name,
                        "quantity": float(qty),
                        "unit_price": str(unit_price),
                        "subtotal": str(line_total.quantize(Decimal("0.01"))),
                        "suggested_category": self._guess_category(name),
                    }
                )
                prev_candidate_name = None
                continue

            m1 = inline_qty_price.match(line)
            if m1:
                name = m1.group(1).strip()
                qty = Decimal(m1.group(2))
                unit_price = _parse_id_number(m1.group(3))
                subtotal = (qty * unit_price).quantize(Decimal("0.01"))
                items.append(
                    {
                        "item_name": name,
                        "quantity": float(qty),
                        "unit_price": str(unit_price.quantize(Decimal("0.01"))),
                        "subtotal": str(subtotal),
                        "suggested_category": self._guess_category(name),
                    }
                )
                prev_candidate_name = None
                continue

            # Simpan sebagai kandidat nama barang jika baris berikutnya adalah "1 x 5,000"
            if any(ch.isalpha() for ch in line) and not re.search(r"\d{4,}", line):
                prev_candidate_name = line
            else:
                prev_candidate_name = None

        return items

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
