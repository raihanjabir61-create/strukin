"""Pengujian RuleBasedReceiptExtractor pada format struk Indonesia nyata."""

from app.receipt_processing.rule_extractor import RuleBasedReceiptExtractor


def test_extract_two_line_indonesian_receipt() -> None:
    ocr_text = (
        "Titik Buket Cab. SAMATA\n"
        "Tanggal 14/12/2026 - 19:37\n"
        "Allena Bouquet Small\n"
        "1 x 125,000 125,000\n"
        "Greeting Card\n"
        "1 x 5,000 5,000\n"
        "Stik ucapan square transparant\n"
        "1 x 5,000 5,000\n"
        "Total 135,000"
    )
    extractor = RuleBasedReceiptExtractor()
    data = extractor.extract_data(ocr_text)

    assert data["store_name"] == "Titik Buket Cab. SAMATA"
    assert data["transaction_date"] == "2026-12-14"
    assert len(data["items"]) == 3
    assert data["items"][0]["item_name"] == "Allena Bouquet Small"
    assert data["items"][0]["unit_price"] == "125000.00"
    assert data["total_amount"] == "135000.00"


def test_extract_leading_qty_indonesian_receipt() -> None:
    ocr_text = (
        "ME Gallery\n"
        "24/Aug/2026\n"
        "1X APPLE IPHONE 17 PRO 24.999.000\n"
        "1X SONY EARPHONE TWS 999.000\n"
        "Grand Total 25.645.200"
    )
    extractor = RuleBasedReceiptExtractor()
    data = extractor.extract_data(ocr_text)

    assert data["store_name"] == "ME Gallery"
    assert data["transaction_date"] == "2026-08-24"
    assert len(data["items"]) == 2
    assert data["items"][0]["unit_price"] == "24999000.00"
    assert data["total_amount"] == "25998000.00"
