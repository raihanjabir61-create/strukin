"""Implementasi GeminiVisionOCRProvider (Vision LLM) melalui interface IOCRProvider (Materi 2 - OCP)."""

import base64
from pathlib import Path
import httpx

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.config import settings

GEMINI_PROMPT = """Baca foto struk belanja ini dengan teliti.
Keluarkan teks terstruktur dalam format baris sederhana berikut (tanpa markdown, tanpa ```):
Baris 1: Nama toko
Baris 2: Tanggal: YYYY-MM-DD (jika tidak ada tanggal, tulis Tanggal: -)
Baris berikutnya (satu baris per item barang yang dibeli):
<Nama Barang> <qty angka> x <harga satuan angka bulat tanpa titik/koma> = <subtotal angka bulat>
Jika ada komponen biaya/potongan di struk, tulis baris-baris berikut (hanya yang ada di struk):
SUBTOTAL <angka>
DISKON <angka positif>
PAJAK <angka>
SERVICE <angka>
BIAYA LAIN <angka>
PEMBULATAN <angka, boleh negatif atau positif>
Baris terakhir:
TOTAL <total akhir yang dibayar, angka bulat tanpa titik/koma>

Catatan penting:
- Pastikan angka kuantitas (misal 1 vs 4) dan harga dibaca sesuai gambar asli.
- Jangan sertakan baris SN, NPWP, alamat, kasir, atau ucapan terima kasih."""


class GeminiVisionOCRProvider(IOCRProvider):
    """Provider OCR berbasis Gemini Vision API untuk akurasi tinggi pada foto struk."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key if api_key is not None else settings.GEMINI_API_KEY
        self._model = model or settings.GEMINI_MODEL
        self._timeout = timeout

    @property
    def provider_name(self) -> str:
        return "gemini_vision"

    def extract_text(self, image_path: str) -> str:
        if not self._api_key:
            raise TransientServiceError("GEMINI_API_KEY belum dikonfigurasi di .env.")

        path = Path(image_path)
        ext = path.suffix.lower()
        mime_type = "image/png" if ext == ".png" else "image/jpeg"

        try:
            image_b64 = base64.b64encode(path.read_bytes()).decode("utf-8")
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{self._model}:generateContent"
            )
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": GEMINI_PROMPT},
                            {"inline_data": {"mime_type": mime_type, "data": image_b64}},
                        ]
                    }
                ],
                "generationConfig": {"temperature": 0.1},
            }

            # Kirim API key melalui header agar tidak pernah tercatat di URL log error
            response = httpx.post(
                url,
                headers={"x-goog-api-key": self._api_key},
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()
            data = response.json()
            text = (
                data["candidates"][0]["content"]["parts"][0]["text"]
                .replace("```", "")
                .strip()
            )
            if not text:
                raise TransientServiceError("Gemini Vision mengembalikan teks kosong.")
            return text
        except TransientServiceError:
            raise
        except httpx.HTTPStatusError as exc:
            raise TransientServiceError(
                f"Gagal memanggil Gemini Vision API: HTTP {exc.response.status_code}"
            ) from exc
        except Exception as exc:
            raise TransientServiceError(
                f"Gagal memanggil Gemini Vision API: {type(exc).__name__}"
            ) from exc
