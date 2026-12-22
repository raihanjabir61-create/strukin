"""Implementasi RuleBasedReceiptExtractor dan MockReceiptExtractor untuk berbagai format struk Indonesia."""

from datetime import date, datetime
from decimal import Decimal
import re

from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor

INDONESIAN_MONTHS = {
    "jan": 1, "januari": 1,
    "feb": 2, "februari": 2,
    "mar": 3, "maret": 3,
    "apr": 4, "april": 4,
    "mei": 5, "may": 5,
    "jun": 6, "juni": 6,
    "jul": 7, "juli": 7,
    "agu": 8, "ags": 8, "agustus": 8, "aug": 8,
    "sep": 9, "sept": 9, "september": 9,
    "okt": 10, "oktober": 10, "oct": 10,
    "nov": 11, "november": 11,
    "des": 12, "desember": 12, "dec": 12,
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

    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{1,2}", cleaned):
        cleaned = cleaned.replace(".", "").replace(",", ".")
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


def _strip_barcode_prefix(line: str) -> str:
    """Menghapus kode barcode (8-14 digit) di awal baris supermarket agar tidak terbaca sebagai qty."""
    # Pola: "8998866200325,3×3,000" atau "8998866200325 3x3,000"
    m_sep = re.match(r"^\d{8,14}[\s,.;:]+(.+)$", line)
    if m_sep:
        return m_sep.group(1).strip()
    # Pola EAN-13 menempel dengan qty: "89988668060221x14,000" -> buang 13 digit pertama
    m_glued = re.match(r"^\d{13}(\d{1,2}\s*[xX×*].+)$", line)
    if m_glued:
        return m_glued.group(1).strip()
    return line


class RuleBasedReceiptExtractor(IReceiptExtractor):
    """Extractor lokal berbasis aturan untuk beragam format struk (minimarket, kafe, resto, toko)."""

    SKIP_PREFIXES = (
        "total", "totai", "tota1", "fotal", "otal",
        "sub total", "subtotal", "subtotai", "subtota", "ubtotal",
        "grand total", "grandtotal", "grandtotai",
        "amount due", "total bayar", "total belanja", "total tagihan", "total pembayaran",
        "diskon", "discount", "potongan", "hemat", "voucher", "promo",
        "tax", "ppn", "pajak", "pb1", "pb 1",
        "service", "ervice", "biaya layanan", "layanan",
        "biaya tambahan", "biaya lain", "ongkir", "biaya kirim", "packaging", "kemasan", "admin",
        "rounding", "pembulatan", "embulatan",
        "dibayar", "bayar", "tunai", "cash", "transfer", "qris", "debit", "kredit", "credit",
        "kembalian", "kembali", "change",
        "tanggal", "tangga", "tgl", "date", "waktu", "jam",
        "id transaksi", "no transaksi", "no.", "struk", "bill", "belum dibayar", "meja", "a.n.",
        "antrian", "kasir", "cashier", "pelanggan", "customer", "member",
        "status", "metode", "sn:", "sn ", "npwp", "phone", "telp", "hp", "wa",
        "catatan", "notes", "note", "points", "poin", "earned",
        "terima kasih", "thanks", "barang yang", "mohon periksa", "silakan ke kasir", "#qty",
    )

    ADDRESS_HINTS = (
        "jl ", "jl.", "j1 ", "jalan ", "blok ", "no.", "rt ", "rw ",
        "kec", "kab", "kota", "indonesia", "+62",
    )

    @property
    def extractor_name(self) -> str:
        return "rule_based"

    def extract_data(self, ocr_text: str) -> dict:
        lines = [_clean_text_token(line) for line in ocr_text.splitlines()]
        lines = [line for line in lines if line]

        store_name, store_found = self._extract_store_name(lines)
        tx_date, date_found = self._extract_date(ocr_text)

        items, summary_lines = self._extract_items_and_summary_lines(lines)
        costs = self._extract_cost_components(summary_lines)

        warnings: list[str] = []
        unidentified: list[str] = []

        if not store_found:
            unidentified.append("store_name")
            warnings.append("Nama toko belum teridentifikasi jelas; mohon periksa manual.")
        if not date_found:
            unidentified.append("transaction_date")
            warnings.append("Tanggal struk tidak terdeteksi jelas; menggunakan tanggal hari ini sebagai default.")

        if not items and costs["receipt_total"] is not None and costs["receipt_total"] > 0:
            fallback_val = costs["receipt_total"]
            items.append(
                {
                    "item_name": "Total Belanja Struk (Periksa Rincian Item)",
                    "quantity": 1,
                    "unit_price": str(fallback_val.quantize(Decimal("0.01"))),
                    "subtotal": str(fallback_val.quantize(Decimal("0.01"))),
                    "suggested_category": "Lainnya",
                }
            )
            unidentified.append("items")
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
            unidentified.append("items")
            warnings.append("Teks barang tidak terdeteksi otomatis; mohon lengkapi secara manual.")

        items_subtotal = sum((Decimal(item["subtotal"]) for item in items), Decimal("0.00")).quantize(Decimal("0.01"))
        discount_amount = costs["discount_amount"]
        tax_amount = costs["tax_amount"]
        service_charge = costs["service_charge"]
        other_charges = costs["other_charges"]
        rounding_amount = costs["rounding_amount"]
        printed_subtotal = costs["printed_subtotal"]
        receipt_total = costs["receipt_total"]

        # Hitung total secara deterministik dari item + komponen biaya
        computed_grand_total = (
            items_subtotal - discount_amount + tax_amount + service_charge + other_charges + rounding_amount
        ).quantize(Decimal("0.01"))

        tax_included = False
        if receipt_total is not None and receipt_total > 0:
            # Cek apakah pajak/service sebenarnya sudah termasuk di harga item (jangan ditambah 2x!)
            net_items = (items_subtotal - discount_amount + rounding_amount).quantize(Decimal("0.01"))
            if (tax_amount > 0 or service_charge > 0) and abs(net_items - receipt_total) <= Decimal("5"):
                tax_included = True
                grand_total = receipt_total
                warnings.append(
                    "Pajak/service terdeteksi sudah termasuk dalam harga barang/subtotal; tidak ditambahkan dua kali."
                )
            elif abs(computed_grand_total - receipt_total) <= Decimal("5"):
                grand_total = receipt_total
            else:
                # Perbedaan lebih dari Rp 5: jadikan total tercetak sebagai acuan utama bila wajar,
                # dan beritahu pengguna jika ada ketidakcocokan
                if receipt_total >= Decimal("100") or items_subtotal < Decimal("1000"):
                    grand_total = receipt_total
                    warnings.append(
                        f"Selisih perhitungan item + biaya (Rp {computed_grand_total:,.0f}) dengan total tercetak "
                        f"di struk (Rp {receipt_total:,.0f}). Total mengacu pada angka struk; mohon periksa."
                    )
                else:
                    grand_total = computed_grand_total
                    warnings.append(
                        f"Angka total tercetak ({receipt_total}) tampak terpotong oleh OCR; "
                        f"menggunakan hasil kalkulasi (Rp {computed_grand_total:,.0f})."
                    )
        else:
            grand_total = computed_grand_total
            unidentified.append("receipt_total")

        if printed_subtotal is not None and abs(items_subtotal - printed_subtotal) > Decimal("50"):
            warnings.append(
                f"Selisih antara jumlah item terbaca (Rp {items_subtotal:,.0f}) dan subtotal struk "
                f"(Rp {printed_subtotal:,.0f}). Kemungkinan ada item terlewat atau salah baca."
            )

        return {
            "store_name": (store_name[:150] if store_name else "Toko Tidak Diketahui"),
            "transaction_date": tx_date,
            "items": items,
            "items_subtotal": str(items_subtotal),
            "discount_amount": str(discount_amount),
            "tax_amount": str(tax_amount),
            "service_charge": str(service_charge),
            "other_charges": str(other_charges),
            "rounding_amount": str(rounding_amount),
            "total_amount": str(grand_total),
            "receipt_total": str(receipt_total) if receipt_total is not None else None,
            "printed_subtotal": str(printed_subtotal) if printed_subtotal is not None else None,
            "tax_included": tax_included,
            "unidentified_fields": unidentified,
            "needs_user_review": True,
            "warnings": warnings,
        }

    def _extract_store_name(self, lines: list[str]) -> tuple[str, bool]:
        for line in lines[:6]:
            lower = line.lower()
            if len(line) < 3 or not any(ch.isalpha() for ch in line):
                continue
            if self._is_metadata_line(line) or any(lower.startswith(h) for h in self.ADDRESS_HINTS):
                continue
            if re.search(r"\d{2}[/-]\d{2}[/-]\d{4}", line):
                continue
            return line, True
        return (lines[0], False) if lines else ("Toko Tidak Diketahui", False)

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
    def _is_item_discount_line(line: str) -> Decimal | None:
        """Mendeteksi baris diskon spesifik item (misal 'DISCOUNT 8,0% -2.000.000')."""
        lower = line.lower()
        if not any(k in lower for k in ("discount", "diskon", "disc", "potongan", "hemat")):
            return None
        match = re.search(r"-\s*([\d]{1,3}(?:[.,]\d{3})+|\d+)", line)
        if not match and "%" in line:
            after_pct = line.split("%")[-1]
            match = re.search(r"([\d]{1,3}(?:[.,]\d{3})+|\d{3,})", after_pct)
        if not match:
            return None
        val = _parse_id_number(match.group(1))
        return val if val > 0 else None

    @staticmethod
    def _extract_cost_components(summary_lines: list[str]) -> dict:
        """Mengekstrak subtotal, diskon, pajak, service charge, biaya lain, pembulatan, dan grand total."""
        printed_subtotal: Decimal | None = None
        grand_total: Decimal | None = None
        regular_total: Decimal | None = None
        discount_amount = Decimal("0.00")
        tax_amount = Decimal("0.00")
        service_charge = Decimal("0.00")
        other_charges = Decimal("0.00")
        rounding_amount = Decimal("0.00")

        num_pattern = re.compile(r"(-?\s*(?:rp\.?\s*)?(?:[\d]{1,3}(?:[.,]\d{3})+|\d+))", re.IGNORECASE)

        for line in summary_lines:
            lower = line.lower()
            compact = lower.replace(" ", "")
            if any(
                tok in compact
                for tok in ("point", "poin", "kembalian", "change", "tunai", "cash", "dibayar", "transfer", "qris")
            ):
                continue

            matches = num_pattern.findall(line)
            if not matches:
                continue
            val = _parse_id_number(matches[-1])

            if any(k in compact for k in ("subtotal", "subtotai", "subtota", "ubtotal")):
                if val > 0:
                    printed_subtotal = val.quantize(Decimal("0.01"))
            elif any(
                k in compact
                for k in (
                    "grandtotal", "grandtotai", "amountdue", "totalbayar",
                    "totalbelanja", "totaltagihan", "totalpembayaran",
                )
            ):
                if val > 0:
                    grand_total = val.quantize(Decimal("0.01"))
            elif any(compact.startswith(k) for k in ("total", "totai", "tota1", "fotal", "otal")) or " total" in lower:
                if val > 0:
                    regular_total = val.quantize(Decimal("0.01"))
            elif any(k in compact for k in ("tax", "ppn", "pajak", "pb1")):
                if val > 0:
                    tax_amount += val.quantize(Decimal("0.01"))
            elif any(k in compact for k in ("service", "ervice", "biayalayanan", "layanan")):
                if val > 0:
                    service_charge += val.quantize(Decimal("0.01"))
            elif any(k in compact for k in ("rounding", "pembulatan", "embulatan")):
                rounding_amount += val.quantize(Decimal("0.01"))
            elif any(
                k in compact
                for k in ("biayatambahan", "biayalain", "ongkir", "biayakirim", "packaging", "kemasan", "admin")
            ):
                if val > 0:
                    other_charges += val.quantize(Decimal("0.01"))
            elif any(k in compact for k in ("diskon", "discount", "potongan", "voucher", "promo")):
                if abs(val) > 0:
                    discount_amount += abs(val).quantize(Decimal("0.01"))

        return {
            "printed_subtotal": printed_subtotal,
            "receipt_total": grand_total or regular_total,
            "discount_amount": discount_amount.quantize(Decimal("0.01")),
            "tax_amount": tax_amount.quantize(Decimal("0.01")),
            "service_charge": service_charge.quantize(Decimal("0.01")),
            "other_charges": other_charges.quantize(Decimal("0.01")),
            "rounding_amount": rounding_amount.quantize(Decimal("0.01")),
        }

    @staticmethod
    def _clean_item_name(name: str) -> str:
        cleaned = _clean_text_token(name)
        cleaned = re.sub(r"^[*•\-]+\s*", "", cleaned).strip()
        cleaned = re.sub(r"^\d+\.\s*", "", cleaned).strip()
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

    def _extract_items_and_summary_lines(self, lines: list[str]) -> tuple[list[dict], list[str]]:
        items: list[dict] = []
        summary_lines: list[str] = []

        # Mendukung x, X, *, dan simbol Unicode × (\u00d7)
        inline_qty_price = re.compile(
            r"^(.+?)\s+(\d{1,3}(?:[.,]\d+)?)\s*[xX×*]\s*(?:rp\.?\s*)?([\d.,]+)(?:\s*=?\s*(?:rp\.?\s*)?([\d.,]+))?$",
            re.IGNORECASE,
        )
        qty_price_only = re.compile(
            r"^(?:.{1,4}\s+)?(\d{1,3}(?:[.,]\d+)?)\s*[xX×*]\s*(?:rp\.?\s*)?([\d.,]+)(?:\s+.*)?$",
            re.IGNORECASE,
        )
        leading_qty_x = re.compile(
            r"^(?:.{1,6}\s)?(\d{1,3})\s*[xX×%*]\s*(.+?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+|\d{4,})(?:\s+.*)?$"
        )
        three_col_item = re.compile(
            r"^(.+?)\s+(\d{1,3})\s+([\d]{1,3}(?:[.,]\d{3})+)\s+([\d]{1,3}(?:[.,]\d{3})+)$"
        )
        leading_qty_space = re.compile(
            r"^(\d{1,2})\s+([A-Za-z].+?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+)$",
            re.IGNORECASE,
        )
        name_and_single_price = re.compile(
            r"^[*•]?\s*([A-Za-z0-9].{2,}?)\s+(?:rp\.?\s*)?([\d]{1,3}(?:[.,]\d{3})+)$",
            re.IGNORECASE,
        )

        summary_keywords = (
            "total", "totai", "tota1", "fotal", "otal",
            "subtotal", "subtotai", "ubtotal", "grandtotal",
            "tax", "ppn", "pajak", "pb1",
            "service", "ervice", "layanan",
            "rounding", "pembulatan", "embulatan",
            "diskon", "discount", "potongan", "voucher", "promo",
            "biaya", "ongkir", "packaging", "kemasan", "admin",
        )

        prev_candidate_name: str | None = None
        last_item_discountable = False
        in_summary_section = False

        for idx, raw_line in enumerate(lines):
            compact_lower = raw_line.lower().replace(" ", "")

            # Diskon spesifik item di bawah barang (sebelum masuk area summary)
            if not in_summary_section:
                disc = self._is_item_discount_line(raw_line)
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

            # Cek apakah baris ini termasuk ringkasan biaya/total
            if any(compact_lower.startswith(sk) for sk in summary_keywords) or "total" in raw_line.lower():
                if not any(tok in compact_lower for tok in ("points", "poin", "earned")):
                    # Jika label (misal "Total") tidak punya angka di baris yang sama, ambil dari baris tetangga
                    if not re.search(r"\d", raw_line):
                        num_re = r"(?:rp\.?\s*)?[\d.,]+"
                        if idx + 1 < len(lines) and re.fullmatch(num_re, lines[idx + 1], re.IGNORECASE):
                            summary_lines.append(f"{raw_line} {lines[idx + 1]}")
                        elif idx > 0 and re.fullmatch(num_re, lines[idx - 1], re.IGNORECASE):
                            summary_lines.append(f"{raw_line} {lines[idx - 1]}")
                        else:
                            summary_lines.append(raw_line)
                    else:
                        summary_lines.append(raw_line)
                    sum_starts = (
                        "subtotal", "ubtotal", "total", "grandtotal", "tax", "ppn",
                        "service", "ervice", "pembulatan", "embulatan", "rounding",
                    )
                    if any(compact_lower.startswith(k) for k in sum_starts):
                        in_summary_section = True
                    prev_candidate_name = None
                    last_item_discountable = False
                    continue

            if idx == 0 or self._is_metadata_line(raw_line):
                prev_candidate_name = None
                last_item_discountable = False
                continue

            lower = raw_line.lower()
            if any(lower.startswith(h) for h in self.ADDRESS_HINTS) or re.search(
                r"\d{1,2}[/-]\d{1,2}[/-]20\d{2}", raw_line
            ):
                prev_candidate_name = None
                continue

            # Bersihkan barcode supermarket sebelum mencocokkan qty x price
            line = _strip_barcode_prefix(raw_line)

            m2 = qty_price_only.match(line)
            if m2 and prev_candidate_name:
                qty = Decimal(m2.group(1).replace(",", "."))
                unit_price = _parse_id_number(m2.group(2))
                if 0 < qty <= 500:
                    # Bersihkan subtotal kanan yang ikut tertempel di nama (misal "1. INDOMIE 6,400")
                    clean_prev = re.sub(r"\s+[\d]{1,3}(?:[.,]\d{3})+$", "", prev_candidate_name).strip()
                    items.append(self._make_item(clean_prev, qty, unit_price))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            m3 = leading_qty_x.match(line)
            if m3:
                qty = Decimal(m3.group(1))
                name = m3.group(2).strip()
                if any(ch.isalpha() for ch in name) and 0 < qty <= 500:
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
                if any(ch.isalpha() for ch in name) and 0 < qty <= 500:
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
                if 0 < qty <= 500 and abs((qty * unit_price) - subtotal) <= Decimal("50"):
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

            # Cek apakah baris berikutnya adalah "qty x price" (format 2 baris)
            next_line = _strip_barcode_prefix(lines[idx + 1]) if idx + 1 < len(lines) else ""
            if next_line and qty_price_only.match(next_line) and any(ch.isalpha() for ch in raw_line):
                prev_candidate_name = raw_line
                continue

            m6 = name_and_single_price.match(line)
            if m6 and not in_summary_section:
                name = m6.group(1).strip()
                price = _parse_id_number(m6.group(2))
                if not re.search(
                    r"\b(?:phone|telp|hp|npwp|point|points|poin|sn|bca|bri|bni|mandiri|harga satuan)\b",
                    lower,
                ):
                    items.append(self._make_item(name, Decimal("1"), price))
                    prev_candidate_name = None
                    last_item_discountable = True
                    continue

            # Pertahankan prev_candidate_name jika baris hanya berisi harga sebelum "qty x harga"
            if (
                prev_candidate_name
                and re.fullmatch(r"(?:rp\.?\s*)?[\d]{1,3}(?:[.,]\d{3})+", raw_line, re.IGNORECASE)
                and idx + 1 < len(lines)
                and qty_price_only.match(_strip_barcode_prefix(lines[idx + 1]))
            ):
                continue

            if any(ch.isalpha() for ch in raw_line) and not re.search(r"\d{4,}", raw_line):
                prev_candidate_name = raw_line
            else:
                prev_candidate_name = None

        return items, summary_lines

    @staticmethod
    def _guess_category(item_name: str) -> str:
        lower = item_name.lower()
        food_kw = (
            "air", "roti", "kopi", "teh", "nasi", "mie",
            "susu", "makan", "minum", "aqua", "indomie", "ayam", "jus",
            "cimory", "frestea", "ice", "kanzler", "minerale", "sedaap",
        )
        if any(k in lower for k in food_kw):
            return "Makanan dan Minuman"
        home_kw = (
            "sabun", "deterjen", "tisu", "pel", "tote", "bag",
            "sapu", "nuvo", "giv", "ciptadent",
        )
        if any(k in lower for k in home_kw):
            return "Kebutuhan Rumah Tangga"
        if any(k in lower for k in ["obat", "vitamin", "masker", "paracetamol", "klinik"]):
            return "Kesehatan"
        if any(k in lower for k in ["bensin", "bbm", "pertalite", "pertamax", "parkir", "tol", "grab", "gojek"]):
            return "Transportasi"
        if any(k in lower for k in ["shampo", "shp", "pasta gigi", "skincare", "parfum", "lotion", "hair", "braven"]):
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
            "items_subtotal": "10000.00",
            "discount_amount": "0.00",
            "tax_amount": "0.00",
            "service_charge": "0.00",
            "other_charges": "0.00",
            "rounding_amount": "0.00",
            "total_amount": "10000.00",
            "receipt_total": None,
            "printed_subtotal": None,
            "tax_included": False,
            "unidentified_fields": [],
            "needs_user_review": True,
            "warnings": ["Hasil berasal dari fallback/mock. Mohon periksa dan koreksi manual."],
        }
