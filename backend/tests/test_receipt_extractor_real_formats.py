"""Pengujian RuleBasedReceiptExtractor & kalkulasi komponen biaya (8+ skenario struk)."""

from datetime import date
from decimal import Decimal
import pytest

from app.business_logic.exceptions import TransactionValidationError
from app.business_logic.services.transaction_service import TransactionService
from app.receipt_processing.rule_extractor import RuleBasedReceiptExtractor


def test_1_simple_receipt_without_tax_or_service() -> None:
    ocr_text = (
        "Alfamart\n"
        "18.7.2024 08:49\n"
        "Cimory\n"
        "2.000\n"
        "1x2.000\n"
        "Kanzler\n"
        "10.000\n"
        "1x10.000\n"
        "Total\n"
        "Rp38.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert data["store_name"] == "Alfamart"
    assert data["transaction_date"] == "2024-07-18"
    assert len(data["items"]) == 2
    assert data["items_subtotal"] == "12000.00"
    assert data["receipt_total"] == "38000.00"
    assert data["total_amount"] == "38000.00"
    assert len(data["warnings"]) >= 1  # Ada selisih karena item belum lengkap


def test_2_receipt_with_tax_ppn() -> None:
    ocr_text = (
        "RESTO NUSANTARA\n"
        "Tanggal: 2026-12-20\n"
        "Nasi Goreng Spesial 2 x 25.000 = 50.000\n"
        "Es Teh Manis 2 x 5.000 = 10.000\n"
        "Subtotal 60.000\n"
        "PPN 11% 6.600\n"
        "Grand Total 66.600"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert len(data["items"]) == 2
    assert data["items_subtotal"] == "60000.00"
    assert data["tax_amount"] == "6600.00"
    assert data["total_amount"] == "66600.00"
    assert data["warnings"] == []


def test_3_pasar_kopi_with_service_charge_and_rounding() -> None:
    ocr_text = (
        "Pasar Kopi Indonesia\n"
        "Tgl 18/12/2026 23:24\n"
        "Ice Kopi Aren (Normal, Less Ice)\n"
        "1 × 28.000 28.000\n"
        "Jus Buah Naga (Normal)\n"
        "1 x 27.000 27.000\n"
        "Ice Kopi Susu (Normal)\n"
        "1 x 22.000 22.000\n"
        "Subtotal 77.000\n"
        "Service 3.850\n"
        "Pembulatan 450\n"
        "TOTAL 81.300"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert data["store_name"] == "Pasar Kopi Indonesia"
    assert data["transaction_date"] == "2026-12-18"
    assert len(data["items"]) == 3
    assert data["items_subtotal"] == "77000.00"
    assert data["service_charge"] == "3850.00"
    assert data["rounding_amount"] == "450.00"
    assert data["total_amount"] == "81300.00"
    assert data["receipt_total"] == "81300.00"
    assert data["warnings"] == []


def test_4_receipt_with_item_and_receipt_discounts() -> None:
    ocr_text = (
        "ME Gallery\n"
        "24/Aug/2026\n"
        "1XAPPLEIPHONE17PRO 24.999.000\n"
        "DISCOUNT 8.0% -2.000.000\n"
        "1X SONYEARPHONETWS 999.000\n"
        "DISCOUNT 35.04% -350.000\n"
        "Tax 2.541.416\n"
        "Rounding -1\n"
        "GrandTotal 26.189.415"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert len(data["items"]) == 2
    assert data["items_subtotal"] == "23648000.00"
    assert data["tax_amount"] == "2541416.00"
    assert data["rounding_amount"] == "-1.00"
    assert data["total_amount"] == "26189415.00"


def test_5_receipt_with_tax_service_other_and_rounding() -> None:
    ocr_text = (
        "BISTRO KOPI\n"
        "19/12/2026\n"
        "1 Pasta Carbonara 65.000\n"
        "1 Matcha Latte 35.000\n"
        "Subtotal 100.000\n"
        "Service Charge 5.000\n"
        "Tax 10.500\n"
        "Biaya Kemasan 2.000\n"
        "Pembulatan -500\n"
        "Amount Due 117.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert data["items_subtotal"] == "100000.00"
    assert data["service_charge"] == "5000.00"
    assert data["tax_amount"] == "10500.00"
    assert data["other_charges"] == "2000.00"
    assert data["rounding_amount"] == "-500.00"
    assert data["total_amount"] == "117000.00"
    assert data["warnings"] == []


def test_6_many_items_supermarket_with_barcodes() -> None:
    ocr_text = (
        "GRAND HERTASNING-MARKET TOSERBA\n"
        "TANGGAL :19/12/2026JAM:19:17:51\n"
        "1. INDOMIE GORENG CABE IJO 6,400\n"
        "099686010718,2x3,200 6,400\n"
        "2. INDOMIE COTO MAKASSAR\n"
        "0896860430512 x3,200 6,400\n"
        "3. MIE SEDAAP SOTO 75GR\n"
        "8998866200325,3×3,000\n"
        "7. GIV BODYWASH 350GR PINK 14,000\n"
        "89988668060221x14,000\n"
        "TOTAL 35,800"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert len(data["items"]) == 4
    assert all(item["quantity"] <= 10 for item in data["items"])
    assert data["items_subtotal"] == "35800.00"
    assert data["total_amount"] == "35800.00"


def test_7_unreadable_items_marks_unidentified_without_guessing_zero() -> None:
    ocr_text = (
        "WARUNG KOPI\n"
        "*** teks kabur tidak terbaca ***\n"
        "Grand Total Rp 45.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert "transaction_date" in data["unidentified_fields"]
    assert "items" in data["unidentified_fields"]
    assert data["total_amount"] == "45000.00"


def test_8_tax_included_does_not_double_count() -> None:
    ocr_text = (
        "KAFE SENJA\n"
        "18 Des 2026\n"
        "1 Kopi Tubruk 20.000\n"
        "1 Pisang Bakar 30.000\n"
        "Subtotal 50.000\n"
        "PPN 5.000\n"
        "Total Bayar 50.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)
    assert data["transaction_date"] == date(2026, 12, 18).isoformat()
    assert data["tax_included"] is True
    assert data["total_amount"] == "50000.00"


def test_deterministic_grand_total_calculation_and_validation() -> None:
    total = TransactionService.calculate_grand_total(
        items_subtotal=Decimal("77000.00"),
        discount_amount=Decimal("2000.00"),
        tax_amount=Decimal("7500.00"),
        service_charge=Decimal("3850.00"),
        other_charges=Decimal("1000.00"),
        rounding_amount=Decimal("150.00"),
        tax_included=False,
    )
    assert total == Decimal("87500.00")

    total_included = TransactionService.calculate_grand_total(
        items_subtotal=Decimal("50000.00"),
        tax_amount=Decimal("5000.00"),
        service_charge=Decimal("2500.00"),
        tax_included=True,
    )
    assert total_included == Decimal("50000.00")

    with pytest.raises(TransactionValidationError):
        TransactionService.calculate_grand_total(
            items_subtotal=Decimal("10000.00"),
            discount_amount=Decimal("20000.00"),
        )
