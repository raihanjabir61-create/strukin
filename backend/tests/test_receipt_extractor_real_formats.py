"""Pengujian RuleBasedReceiptExtractor pada berbagai format struk Indonesia."""

from app.receipt_processing.rule_extractor import RuleBasedReceiptExtractor


def test_extract_two_line_indonesian_receipt_ignores_totai_typo() -> None:
    ocr_text = (
        "Ticih B-het\n"
        "Tanggal 14/12/2026 - 19:37\n"
        "Allena Bouquet Small\n"
        "1 x 125,000 125,000\n"
        "Greeting Card\n"
        "1 x 5,000 5,000\n"
        "Stik ucapan square transparant\n"
        "1 x 5,000 5,000\n"
        "Totai 135,000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)

    assert data["store_name"] == "Ticih B-het"
    assert data["transaction_date"] == "2026-12-14"
    assert len(data["items"]) == 3
    assert data["total_amount"] == "135000.00"
    assert data["receipt_total"] == "135000.00"


def test_extract_me_gallery_receipt_with_discounts_and_asterisk_item() -> None:
    ocr_text = (
        "mEGallery\n"
        "24/Aug/2026\n"
        "1XAPPLEIPHONE17PRO 24.999.000\n"
        "256GBDEEPBLUE\n"
        "SN:350718262006169\n"
        "DISCOUNT 8.0% -2.000.000\n"
        "1XSONYEARPHONETWS 999.000\n"
        "DISCOUNT 35.04% -350.000\n"
        "1XAPPLEPOWERADAPTER 449.000\n"
        "SN:SC4H54625UF5PK84AM\n"
        "DISCOUNT 100.0% -449.000\n"
        "1X MEGAPROTECT 999.000\n"
        "*ZAGGCASEIPHONE17 599.000\n"
        "1XDEVIATEMP.GLASSIPH 499.000\n"
        "DISCOUNT 20.0% -99.800\n"
        "1X MEGALLERYTOTEBAG 1.000\n"
        "DISCOUNT 100.0% -1.000\n"
        "Total 23.103.785\n"
        "Tax 2.541.416\n"
        "GrandTotal 25.645.200"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)

    assert data["store_name"] == "mEGallery"
    assert data["transaction_date"] == "2026-08-24"
    assert len(data["items"]) == 7
    assert data["total_amount"] == "25645200.00"
    assert data["receipt_total"] == "25645200.00"
    assert data["warnings"] == []


def test_extract_minimarket_and_resto_formats() -> None:
    ocr_text = (
        "INDOMARET SAMATA\n"
        "Tanggal: 2026-12-18\n"
        "AQUA 600ML 2 3.500 7.000\n"
        "1 Roti Cokelat 12.000\n"
        "Total 19.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)

    assert data["store_name"] == "INDOMARET SAMATA"
    assert len(data["items"]) == 2
    assert data["items"][0]["quantity"] == 2.0
    assert data["items"][0]["subtotal"] == "7000.00"
    assert data["total_amount"] == "19000.00"


def test_fallback_to_printed_total_when_items_unreadable() -> None:
    ocr_text = (
        "WARUNG KOPI\n"
        "18 Des 2026\n"
        "*** teks kabur ***\n"
        "Grand Total Rp 45.000"
    )
    data = RuleBasedReceiptExtractor().extract_data(ocr_text)

    assert data["transaction_date"] == "2026-12-18"
    assert len(data["items"]) == 1
    assert data["total_amount"] == "45000.00"
