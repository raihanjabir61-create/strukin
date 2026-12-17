"""Pengujian unit GeminiVisionOCRProvider (dengan mock httpx, tanpa API key nyata)."""

from pathlib import Path
import pytest

from app.business_logic.exceptions import TransientServiceError
from app.receipt_processing.gemini_vision_ocr import GeminiVisionOCRProvider
from app.receipt_processing.rule_extractor import RuleBasedReceiptExtractor


def test_gemini_vision_raises_transient_when_api_key_missing(tmp_path: Path) -> None:
    img = tmp_path / "struk.jpg"
    img.write_bytes(b"fake-jpg")
    provider = GeminiVisionOCRProvider(api_key="")
    with pytest.raises(TransientServiceError):
        provider.extract_text(str(img))


def test_gemini_vision_extracts_and_parses_with_rule_extractor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    img = tmp_path / "struk.jpg"
    img.write_bytes(b"fake-jpg")

    class FakeResponse:
        def raise_for_status(self) -> None:
            pass

        def json(self) -> dict:
            return {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "ME Gallery\n"
                                        "Tanggal: 2026-08-24\n"
                                        "Apple iPhone 17 Pro 1 x 24999000 = 24999000\n"
                                        "Sony Earphone TWS 1 x 999000 = 999000\n"
                                        "TOTAL 25998000"
                                    )
                                }
                            ]
                        }
                    }
                ]
            }

    monkeypatch.setattr("httpx.post", lambda *args, **kwargs: FakeResponse())

    provider = GeminiVisionOCRProvider(api_key="dummy-key-for-test")
    ocr_text = provider.extract_text(str(img))
    extracted = RuleBasedReceiptExtractor().extract_data(ocr_text)

    assert extracted["store_name"] == "ME Gallery"
    assert extracted["transaction_date"] == "2026-08-24"
    assert len(extracted["items"]) == 2
    assert extracted["items"][0]["quantity"] == 1.0
    assert extracted["total_amount"] == "25998000.00"
