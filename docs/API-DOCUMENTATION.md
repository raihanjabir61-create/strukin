# API DOCUMENTATION (DESIGN) — STRUKIN

**Base URL:** `http://localhost:8000`  
**Swagger / OpenAPI UI:** `http://localhost:8000/docs`  
**Format Pertukaran Data:** `application/json` (kecuali upload file menggunakan `multipart/form-data`)  
**Autentikasi:** Bearer Token (`Authorization: Bearer <token>`) untuk seluruh endpoint terproteksi.

---

## 1. Authentication

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Registrasi pengguna baru | `201 Created` |
| `POST` | `/api/auth/login` | Login dan mendapatkan access token | `200 OK` |
| `GET` | `/api/auth/me` | Mendapatkan profil pengguna aktif | `200 OK` |

**Contoh Error Auth:** `400/409` (Email sudah terdaftar), `401 Unauthorized` (Token tidak valid / kredensial salah), `422 Unprocessable Entity` (Format email/password tidak valid).

---

## 2. Receipts (Upload, OCR, AI, Review & Konfirmasi)

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/receipts/upload` | Upload foto struk, jalankan OCR → AI Extractor → AI Evaluator | `201 Created` |
| `GET` | `/api/receipts` | Daftar riwayat struk milik pengguna | `200 OK` |
| `GET` | `/api/receipts/{receipt_id}` | Detail metadata & status struk | `200 OK` |
| `GET` | `/api/receipts/{receipt_id}/result` | Hasil ekstraksi + `GradingSummary` untuk halaman review | `200 OK` |
| `POST` | `/api/receipts/{receipt_id}/confirm` | Konfirmasi hasil (yang sudah dikoreksi user) menjadi transaksi | `201 Created` |
| `DELETE` | `/api/receipts/{receipt_id}` | Menghapus data struk milik pengguna | `200 OK` |

### Contoh Response `POST /api/receipts/upload` (`201 Created`)
```json
{
  "receipt_id": 1,
  "processing_status": "waiting_for_review",
  "source_type": "mock",
  "fallback_activated": false,
  "ocr_text": "CONTOH MINIMARKET\nAir Mineral 1x 5000\nRoti 1x 12000\nTOTAL 17000",
  "extracted_data": {
    "store_name": "Contoh Minimarket",
    "transaction_date": "2026-12-14",
    "items": [
      {
        "item_name": "Air Mineral",
        "quantity": 1,
        "unit_price": "5000.00",
        "subtotal": "5000.00",
        "suggested_category": "Makanan dan Minuman"
      }
    ],
    "total_amount": "5000.00",
    "needs_user_review": true,
    "warnings": []
  },
  "evaluation": {
    "grade": "A",
    "similarity_score": 0.95,
    "notes": "Evaluasi simulasi: seluruh field utama terdeteksi lengkap."
  }
}
```

---

## 3. Transactions (CRUD)

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/transactions` | Membuat transaksi baru secara manual | `201 Created` |
| `GET` | `/api/transactions` | Daftar transaksi milik pengguna (filter: `month`, `year`, `category_id`) | `200 OK` |
| `GET` | `/api/transactions/{transaction_id}` | Detail transaksi beserta `items` | `200 OK` |
| `PUT` | `/api/transactions/{transaction_id}` | Memperbarui data transaksi dan item | `200 OK` |
| `DELETE` | `/api/transactions/{transaction_id}` | Menghapus transaksi milik pengguna | `200 OK` |

### Aturan Validasi Pydantic & Bisnis (`TransactionCreate` / `TransactionUpdate`)
- `store_name`: string tidak boleh kosong.
- `transaction_date`: format tanggal valid (`YYYY-MM-DD`).
- `items`: minimal 1 item; `quantity > 0`; `unit_price >= 0`.
- `subtotal` dan `total_amount` dihitung ulang secara deterministik di backend menggunakan `Decimal`.
- Kepemilikan dicek di backend: jika `transaction.user_id != current_user.id`, kembalikan `403 Forbidden` (atau `404 Not Found` jika tidak ada).

---

## 4. Categories

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/categories` | Daftar kategori bawaan + kategori milik pengguna | `200 OK` |
| `POST` | `/api/categories` | Membuat kategori custom baru | `201 Created` |
| `PUT` | `/api/categories/{category_id}` | Mengubah kategori milik pengguna | `200 OK` |
| `DELETE` | `/api/categories/{category_id}` | Menghapus kategori milik pengguna (gagal `409 Conflict` jika masih dipakai transaksi) | `200 OK` |

---

## 5. Dashboard & Reports

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/dashboard/summary` | Total pengeluaran, jumlah transaksi, rata-rata (query: `month`, `year`) | `200 OK` |
| `GET` | `/api/dashboard/categories` | Total pengeluaran per kategori pada periode terpilih | `200 OK` |
| `GET` | `/api/dashboard/trends` | Tren pengeluaran harian/bulanan | `200 OK` |
| `GET` | `/api/reports/monthly` | Laporan ringkasan bulanan | `200 OK` |
| `GET` | `/api/reports/transactions` | Data transaksi lengkap untuk laporan periode | `200 OK` |

---

## 6. Audit Logs & Health

| Method | Endpoint | Deskripsi | Status Sukses |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/audit-logs` | Statistik `MemoryLogTracker` (total request, frekuensi status, endpoint per status, IP unik) + riwayat dari DB | `200 OK` |
| `GET` | `/health` | Cek status kesehatan API & koneksi database | `200 OK` |

---

## 7. Standar Error Response
Semua error domain dan validasi mengembalikan format JSON yang konsisten tanpa membocorkan stack trace internal:
```json
{
  "error_code": "RECEIPT_NOT_FOUND",
  "message": "Struk tidak ditemukan atau Anda tidak memiliki akses.",
  "details": null
}
```
