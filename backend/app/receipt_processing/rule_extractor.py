"""Implementasi RuleBasedReceiptExtractor dan MockReceiptExtractor untuk berbagai format struk Indonesia."""

from datetime import date, datetime
from decimal import Decimal
import re

from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor

INDONESIAN_MONTHS = {
    "jan": 1,
    "januari": 1,
    "feb": 2,
    "februari": 2,
    "mar": 3,
    "maret": 3,
    "apr": 4,
    "april": 4,
    "mei": 5,
    "may": 5,
    "jun": 6,
    "juni": 6,
    "jul": 7,
    "juli": 7,
    "agu": 8,
    "ags": 8,
    "agustus": 8,
    "aug": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "okt": 10,
    "oktober": 10,
    "oct": 10,
    "nov": 11,
    "november": 11,
    "des": 12,
    "desember": 12,
    "dec": 12,
}


def _parse_id_number(raw: str) -> Decimal:
    """Mengubah string angka format Indonesia/umum (125,000 / 24.999.000 / Rp 15.000,-) menjadi Decimal."""
    cleaned = raw.strip()
    cleaned = re.sub(r"(?i)^rp\.?\s*", "", cleaned)
    cleaned = cleaned.rstrip(",-")
    cleaned = cleaned.replace(" ", "")

    negative = cleaned.startswith("-")
    if negative:
        cleaned = cleaned[1:]

    # Format campuran ribuan titik + desimal koma, misal 25.645,50
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{1,2}", cleaned):
        cleaned = cleaned.replace(".", "").replace(",", ".")
    # Format ribuan titik atau koma (125,000 atau 24.999.000)
    elif re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", cleaned):
        cleaned = cleaned.replace(".", "").replace(",", "")
    else:
        cleaned = cleaned.replace(",", "")

    val = Decimal(cleaned)
    return -val if negative else val


def _clean_text_token(text: str) -> str:
    """Membersihkan noise karakter pinggir khas hasil OCR struk."""
    cleaned = text.strip(" |[]{}~`_;:")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


class RuleBasedReceiptExtractor(IReceiptExtractor):
    """Extractor lokal berbasis aturan untuk beragam format struk belanja Indonesia."""

    SKIP_PREFIXES = (
        "total",
        "totai",
        "tota1",
        "fotal",
        "sub total",
        "subtotal",
        "subtotai",
        "subtota",
        "grand total",
        "grandtotal",
        "grandtotai",
        "diskon",
        "discount",
        "potongan",
        "hemat",
        "tax",
        "ppn",
        "pajak",
        "service",
        "rounding",
        "pembulatan",
        "dibayar",
        "bayar",
        "tunai",
        "cash",
        "transfer",
        "qris",
        "debit",
        "kredit",
        "credit",
        "kembalian",
        "kembali",
        "change",
        "tanggal",
        "tangga",
        "tgl",
        "date",
        "waktu",
        "jam",
        "id transaksi",
        "no transaksi",
        "no.",
        "struk",
        "antrian",
        "kasir",
        "cashier",
        "pelanggan",
        "customer",
        "member",
        "status",
        "metode",
        "sn:",
        "sn ",
        "npwp",
        "phone",
        "telp",
        "hp",
        "wa",
        "catatan",
        "notes",
        "note",
        "points",
        "poin",
        "earned",
        "terima kasih",
        "thanks",
        "barang yang",
        "mohon periksa",
    )

    ADDRESS_HINTS = ("jl ", "jl.", "j1 ", "jalan ", "blok ", "no.", "rt ", "rw ", "kec", "kab", "kota", "indonesia")

    @property
    def extractor_name(self) -> str:
        return "rule_based"

    def extract_data(self, ocr_text: str) -> dict:
        lines = [_clean_text_token(line) for line in ocr_text.splitlines()]
        lines = [line for line in lines if line]

        store_name = self._extract_store_name(lines)
        tx_date, date_found = self._extract_date(ocr_text)
        printed_total = self._extract_printed_total(lines)
        tax_amount = self._extract_tax_amount(lines)
        items = self._extract_items(lines)

        warnings: list[str] = []
        if not date_found:
            warnings.append("Tanggal struk tidak terdeteksi jelas; menggunakan tanggal hari ini.")

        if not items and printed_total is not None and printed_total > 0:
            items.append(
                {
                    "item_name": "Total Belanja Struk (Periksa Rincian Item)",
                    "quantity": 1,
                    "unit_price": str(printed_total.quantize(Decimal("0.01"))),
                    "subtotal": str(printed_total.quantize(Decimal("0.01"))),
                    "suggested_category": "Lainnya",
                }
            )
            warnings.append("Rincian item per baris belum terbaca otomatis; total diambil dari Total Struk.")
        elif not items:
            items.append(
                {
                    "item_name": "Item Struk (Periksa Manual)",
                    "quantity": 1,
                    "unit_price": "0.00",
                    "subtotal": "0.00",
                    "suggested_category": "Lainnya",
                }
            )
            warnings.append("Teks barang tidak terdeteksi otomatis; mohon lengkapi secara manual.")

        computed_total = sum((Decimal(item["subtotal"]) for item in items), Decimal("0.00"))

        # Jika ada selisih dengan printed_total yang tepat sama dengan pajak/service, tambahkan agar total klop
        if printed_total is not None and printed_total > 0:
            diff = printed_total - computed_total
            if tax_amount is not None and tax_amount > 0 and abs(diff - tax_amount) <= Decimal("5"):
                items.append(
                    {
                        "item_name": "Pajak / PPN",
                        "quantity": 1,
                        "unit_price": str(tax_amount.quantize(Decimal("0.01"))),
                        "subtotal": str(tax_amount.quantize(Decimal("0.01"))),
                        "suggested_category": "Lainnya",
                    }
                )
                computed_total += tax_amount
            elif abs(diff) > Decimal("100"):
                warnings.append(
                    f"Selisih antara jumlah item (Rp {computed_total:,.0f}) dan total tertulis di struk "
                    f"(Rp {printed_total:,.0f}). Mohon periksa kembali rincian barang/diskon/pajak."
                )

        return {
            "store_name": store_name[:150] or "Toko Tidak Diketahui",
            "transaction_date": tx_date,
            "items": items,
            "total_amount": str(computed_total.quantize(Decimal("0.01"))),
            "receipt_total": str(printed_total.quantize(Decimal("0.01"))) if printed_total is not None else None,
            "needs_user_review": True,
            "warnings": warnings,
        }

    def _extract_store_name(self, lines: list[str]) -> str:
        for line in lines[:6]:
            lower = line.lower()
            if len(line) < 3 or not any(ch.isalpha() for ch in line):
                continue
            if self._is_metadata_line(line) or any(lower.startswith(h) for h in self.ADDRESS_HINTS):
                continue
            if re.search(r"\d{2}[/-]\d{2}[/-]\d{4}", line):
                continue
            return line
        return lines[0] if lines else "Toko Tidak Diketahui"

    @staticmethod
    def _extract_date(ocr_text: str) -> tuple[str, bool]:
        iso_match = re.search(r"(\d{4}-\d{2}-\d{2})", ocr_text)
        if iso_match:
            return iso_match.group(1), True

        dmy_match = re.search(r"(\d{1,2})[./-](\d{1,2})[./-](20\d{2})", ocr_text)
        if dmy_match:
            day, month, year = int(dmy_match.group(1)), int(dmy_match.group(2)), int(dmy_match.group(3))
            if 1 <= month <= 12 and 1 <= day <= 31:
                try:
                    return date(year, month, day).isoformat(), True
                except ValueError:
                    pass

        d_mon_y = re.search(r"(\d{1,2})[./\s-]+([A-Za-z]{3,9})[./\s-]+(20\d{2})", ocr_text)
        if d_mon_y:
            day = int(d_mon_y.group(1))
            mon_str = d_mon_y.group(2).lower()
            year = int(d_mon_y.group(3))
            month = INDONESIAN_MONTHS.get(mon_str)
            if month and 1 <= day <= 31:
                try:
                    return date(year, month, day).isoformat(), True
                except ValueError:
                    pass
            try:
                parsed = datetime.strptime(f"{day}/{mon_str}/{year}", "%d/%b/%Y").date()
                return parsed.isoformat(), True
            except ValueError:
                pass

        return date.today().isoformat(), False

    @staticmethod
    def _extract_printed_total(lines: list[str]) -> Decimal | None:
        """Mengambil total akhir yang tertulis pada struk (prioritas Grand Total -> Total)."""
        grand_total: Decimal | None = None
        regular_total: Decimal | None = None
        subtotal_val: Decimal | None = None

        num_pattern = re.compile(r"(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+|\d{4,})(?:\b|$)", re.IGNORECASE)

        for line in lines:
            lower = line.lower().replace(" ", "")
            if "point" in lower or "poin" in lower:
                continue
            matches = num_pattern.findall(line)
            if not matches:
                continue
            val = _parse_id_number(matches[-1])
            if val <= 0:
                continue
            if any(
                k in lower
                for k in ("grandtotal", "grandtotai", "totalbayar", "totalbelanja", "totaltagihan")
            ):
                grand_total = val
            elif "subtotal" in lower or "subtotai" in lower or "subtota" in lower:
                subtotal_val = val
            elif lower.startswith(("total", "totai", "tota1", "fotal")) or " total" in line.lower():
                regular_total = val

        return grand_total or regular_total or subtotal_val

    @staticmethod
    def _extract_tax_amount(lines: list[str]) -> Decimal | None:
        num_pattern = re.compile(r"([\d]{1,3}(?:[.,]\d{3})+|\d{3,})")
        for line in lines:
            lower = line.lower()
            if lower.startswith(("tax", "ppn", "pajak", "service")):
                matches = num_pattern.findall(line)
                if matches:
                    val = _parse_id_number(matches[-1])
                    if val > 0:
                        return val
        return None

    def _is_metadata_line(self, line: str) -> bool:
        lower = line.lower().strip()
        compact = lower.replace(" ", "")
        if any(
            lower.startswith(prefix) or compact.startswith(prefix.replace(" ", ""))
            for prefix in self.SKIP_PREFIXES
        ):
            return True
        if re.fullmatch(r"[-_=.*]+", lower):
            return True
        if any(h in lower for h in ("npwp", "customer care", "http://", "https://", "www.")):
            return True
        return False

    @staticmethod
    def _is_discount_line(line: str) -> Decimal | None:
        """Mendeteksi baris diskon item (misal 'DISCOUNT 8,0% -2.000.000') dan mengembalikan nilai positifnya."""
        lower = line.lower()
        if not any(k in lower for k in ("discount", "diskon", "disc", "potongan", "hemat")):
            return None
        # Prioritaskan angka setelah tanda minus, jika tidak ada ambil angka harga di ujung setelah '%'
        match = re.search(r"-\s*([\d]{1,3}(?:[.,]\d{3})+|\d+)", line)
        if not match and "%" in line:
            after_pct = line.split("%")[-1]
            match = re.search(r"([\d]{1,3}(?:[.,]\d{3})+|\d{3,})", after_pct)
        if not match:
            return None
        val = _parse_id_number(match.group(1))
        return val if val > 0 else None

    @staticmethod
    def _clean_item_name(name: str) -> str:
        cleaned = _clean_text_token(name)
        cleaned = re.sub(r"^[*•\-]+\s*", "", cleaned).strip()
        return cleaned[:200]

    def _make_item(self, name: str, qty: Decimal, unit_price: Decimal, subtotal: Decimal | None = None) -> dict:
        clean_name = self._clean_item_name(name) or "Item Struk"
        calc_sub = (subtotal if subtotal is not None else qty * unit_price).quantize(Decimal("0.01"))
        return {
            "item_name": clean_name,
            "quantity": float(qty),
            "unit_price": str(unit_price.quantize(Decimal("0.01"))),
            "subtotal": str(calc_sub),
            "suggested_category": self._guess_category(clean_name),
        }

    def _extract_items(self, lines: list[str]) -> list[dict]:
        items: list[dict] = []

        # Pola 1: "<nama> <qty> x <harga> [= subtotal]"
        inline_qty_price = re.compile(
            r"^(.+?)\s+(\d+(?:[.,]\d+)?)\s*[xX*]\s*(?:rp\.?\s*)?([\d.,]+)(?:\s*=?\s*(?:rp\.?\s*)?([\d.,]+))?$",
            re.IGNORECASE,
        )
        # Pola 2: Baris qty x price saja (format 2 baris seperti Titik Buket)
        qty_price_only = re.compile(
            r"^(?:.{1,4}\s+)?(\d+(?:[.,]\d+)?)\s*[xX*]\s*(?:rp\.?\s*)?([\d.,]+)(?:\s+.*)?$",
            re.IGNORECASE,
        )
        # Pola 3: Leading qty "<qty>X <nama> <harga>" (format ME Gallery, dengan/tanpa spasi setelah X)
        leading_qty_x = re.compile(
            r"^(?:.{1,6}\s)?(\d+)\s*[xX%*]\s*(.+?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+|\d{4,})(?:\s+.*)?$"
        )
        # Pola 4: Kolom minimarket "<nama> <qty> <harga_satuan> <subtotal>"
        three_col_item = re.compile(
            r"^(.+?)\s+(\d{1,3})\s+([\d]{1,3}(?:[.,]\d{3})+)\s+([\d]{1,3}(?:[.,]\d{3})+)$"
        )
        # Pola 5: Resto/POS "<qty> <nama> <subtotal>" (tanpa 'x')
        leading_qty_space = re.compile(
            r"^(\d{1,2})\s+([A-Za-z].+?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+)$",
            re.IGNORECASE,
        )
        # Pola 6: Nama barang + satu harga di kanan "<nama> <harga>"
        name_and_single_price = re.compile(
            r"^[*•]?\s*([A-Za-z].{2,}?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+)$",
            re.IGNORECASE,
        )

        footer_prefixes = (
            "total",
            "totai",
            "tota1",
            "fotal",
            "subtotal",
            "sub total",
            "subtotai",
            "grand total",
            "grandtotal",
            "tax",
            "ppn",
            "pajak",
            "rounding",
            "dibayar",
            "transfer",
            "kembalian",
            "change",
            "notes",
            "catatan",
        )

        prev_candidate_name: str | None = None
        last_item_discountable = False

        for idx, line in enumerate(lines):
            # Cek diskon item tepat setelah item (meskipun di antara item dan diskon ada baris varian/SN)
            disc = self._is_discount_line(line)
            if disc is not None and items and last_item_discountable:
                last = items[-1]
                old_sub = Decimal(last["subtotal"])
                qty = Decimal(str(last["quantity"]))
                new_sub = max(Decimal("0.00"), old_sub - disc)
                new_unit = (new_sub / qty).quantize(Decimal("0.01"))
                last["subtotal"] = str(new_sub.quantize(Decimal("0.01")))
                last["unit_price"] = str(new_unit)
                prev_candidate_name = None
                continue

            if idx == 0 or self._is_metadata_line(line):
                prev_candidate_name = None
                compact_lower = line.lower().replace(" ", "")
                if any(compact_lower.startswith(fp.replace(" ", "")) for fp in footer_prefixes):
                    last_item_discountable = False
                continue

            # Jangan jadikan baris header alamat/tanggal/jam sebagai item
            lower = line.lower()
            if any(lower.startswith(h) for h in self.ADDRESS_HINTS) or re.search(
                r"\d{1,2}[/-]\d{1,2}[/-]20\d{2}", line
            ):
                prev_candidate_name = None
                continue

            m2 = qty_price_only.match(line)
            if m2 and prev_candidate_name:
                qty = Decimal(m2.group(1).replace(",", "."))
                unit_price = _parse_id_number(m2.group(2))
                items.append(self._make_item(prev_candidate_name, qty, unit_price))
                prev_candidate_name = None
                last_item_discountable = True
                continue

            m3 = leading_qty_x.match(line)
            if m3:
                qty = Decimal(m3.group(1))
                name = m3.group(2).strip()
                if any(ch.isalpha() for ch in name) and qty > 0:
                    line_total = _parse_id_number(m3.group(3))
                    unit_price = (line_total / qty).quantize(Decimal("0.01"))
                    items.append(self._make_item(name, qty, unit_price, subtotal=line_total))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            m1 = inline_qty_price.match(line)
            if m1:
                name = m1.group(1).strip()
                qty = Decimal(m1.group(2).replace(",", "."))
                unit_price = _parse_id_number(m1.group(3))
                if any(ch.isalpha() for ch in name) and qty > 0:
                    items.append(self._make_item(name, qty, unit_price))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            m4 = three_col_item.match(line)
            if m4:
                name = m4.group(1).strip()
                qty = Decimal(m4.group(2))
                unit_price = _parse_id_number(m4.group(3))
                subtotal = _parse_id_number(m4.group(4))
                if qty > 0 and abs((qty * unit_price) - subtotal) <= Decimal("50"):
                    items.append(self._make_item(name, qty, unit_price, subtotal=subtotal))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            m5 = leading_qty_space.match(line)
            if m5:
                qty = Decimal(m5.group(1))
                name = m5.group(2).strip()
                line_total = _parse_id_number(m5.group(3))
                if 1 <= qty <= 99:
                    unit_price = (line_total / qty).quantize(Decimal("0.01"))
                    items.append(self._make_item(name, qty, unit_price, subtotal=line_total))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            m6 = name_and_single_price.match(line)
            if m6:
                name = m6.group(1).strip()
                price = _parse_id_number(m6.group(2))
                # Hindari salah baca nomor telepon/NPWP/poin sebagai item (gunakan batas kata \b)
                if not re.search(r"\b(?:phone|telp|hp|npwp|point|points|poin|sn|bca|bri|bni|mandiri)\b", lower):
                    items.append(self._make_item(name, Decimal("1"), price))
                    prev_candidate_name = None
                    last_item_discountable = True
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
        food_kw = (
            "air", "roti", "kopi", "teh", "nasi", "mie",
            "susu", "makan", "minum", "aqua", "indomie", "ayam", "jus",
        )
        if any(k in lower for k in food_kw):
            return "Makanan dan Minuman"
        if any(k in lower for k in ["sabun", "deterjen", "tisu", "pel", "tote", "bag", "sapu"]):
            return "Kebutuhan Rumah Tangga"
        if any(k in lower for k in ["obat", "vitamin", "masker", "paracetamol", "klinik"]):
            return "Kesehatan"
        if any(k in lower for k in ["bensin", "bbm", "pertalite", "pertamax", "parkir", "tol", "grab", "gojek"]):
            return "Transportasi"
        if any(k in lower for k in ["shampo", "pasta gigi", "skincare", "parfum", "lotion"]):
            return "Perawatan Pribadi"
        ent_kw = (
            "tiket", "bioskop", "bouquet", "buket", "greeting", "gift",
            "case", "iphone", "earphone", "adapter", "glass",
        )
        if any(k in lower for k in ent_kw):
            return "Hiburan"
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
            "receipt_total": None,
            "needs_user_review": True,
            "warnings": ["Hasil berasal dari fallback/mock. Mohon periksa dan koreksi manual."],
        }
