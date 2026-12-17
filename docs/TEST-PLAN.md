# TEST PLAN & VERIFICATION MATRIX — STRUKIN

**Versi:** 1.0 (Final Fase 3)  
*Catatan: Kolom `Actual Result` dan `Bukti` diisi hanya berdasarkan hasil pengujian nyata pada Fase 8.*

---

## 1. Pengujian Materi 1 — Immutable Data Structure & Audit Log

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-M1-01** | Membuat `LogEntry(ip_address, endpoint, status_code)` | Object bersifat immutable (`AttributeError` jika diubah) | *Belum diuji* | Pending |
| **T-M1-02** | Catat request sukses (200/201) dan gagal (404, 500) ke `MemoryLogTracker` | Total request, `Counter` per status, `defaultdict(list)` endpoint per status, dan `set` IP unik akurat | *Belum diuji* | Pending |
| **T-M1-03** | Aktivitas upload, confirm, CRUD transaksi | Tercatat permanen di tabel PostgreSQL `audit_logs` tanpa menyimpan password/token | *Belum diuji* | Pending |

---

## 2. Pengujian Materi 2 — Lima Prinsip SOLID

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-M2-01** | Tukar `TesseractOCRProvider` dengan `MockOCRProvider` via constructor injection | `ReceiptProcessingService` berjalan normal tanpa mengubah kode service & tanpa `isinstance()` | *Belum diuji* | Pending |
| **T-M2-02** | Tambah implementasi baru (`StrictCompletenessEvaluator`) pada `IAIEvaluator` | Membuktikan OCP & LSP tanpa memodifikasi service utama | *Belum diuji* | Pending |

---

## 3. Pengujian Materi 4 & 5 — Layered Architecture, Error Handling & Database

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-DB-01** | CRUD transaksi & item (`insert`, `select`, `update`, `delete`) | Data tersimpan relasional di `transactions` & `transaction_items` dengan tipe `Numeric` | *Belum diuji* | Pending |
| **T-DB-02** | Uji Foreign Key & isolasi `user_id` | User B tidak bisa mengakses/mengubah transaksi User A (`403`/`404`) | *Belum diuji* | Pending |
| **T-ERR-01** | Akses ID tidak ditemukan atau file upload ilegal | Mengembalikan `ReceiptNotFoundError` (`404`) atau `InvalidReceiptFileError` (`400`/`422`) tanpa crash | *Belum diuji* | Pending |

---

## 4. Pengujian Materi 6 — REST API & Validasi Pydantic

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-API-01** | `POST /api/transactions` dengan payload valid | Mengembalikan HTTP `201 Created` dan tersimpan di DB | *Belum diuji* | Pending |
| **T-API-02** | `GET /api/transactions` | Mengembalikan HTTP `200 OK` | *Belum diuji* | Pending |
| **T-API-03** | Payload tidak valid (field kosong, tipe salah, harga/kuantitas negatif, email duplikat) | Ditolak dengan HTTP `422` / `409` dan pesan jelas | *Belum diuji* | Pending |
| **T-API-04** | Akses `/docs` | Swagger UI tampil dan seluruh endpoint terdokumentasi | *Belum diuji* | Pending |

---

## 5. Pengujian Materi 7 — AI Evaluator (`MockAIEvaluator`)

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-EV-01** | Evaluasi hasil ekstraksi lengkap | Mengembalikan `GradingSummary` valid (`grade` A/B/C/D, `similarity_score` 0.0–1.0, `notes`) | *Belum diuji* | Pending |
| **T-EV-02** | Uji validasi Pydantic dengan nilai `similarity_score` > 1.0 atau grade ilegal | `ValidationError` dari Pydantic | *Belum diuji* | Pending |
| **T-EV-03** | Ganti implementasi `IAIEvaluator` di service | Service tetap berjalan sesuai kontrak interface | *Belum diuji* | Pending |

---

## 6. Pengujian Materi 8 — Retry, Exponential Backoff & Fallback (4 Skenario Wajib)

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-RF-01** | Layanan berhasil pada percobaan pertama | Sukses tanpa retry (`attempt_number = 1`, `fallback_activated = false`) | *Belum diuji* | Pending |
| **T-RF-02** | Layanan gagal sementara 2x lalu berhasil di percobaan ke-3 | Jeda bertambah bertahap (exponential backoff), akhirnya sukses | *Belum diuji* | Pending |
| **T-RF-03** | Layanan gagal terus hingga maks 3x retry habis | Berhenti setelah maks 3 retry; semua percobaan tercatat di structured JSON log | *Belum diuji* | Pending |
| **T-RF-04** | Fallback aktif setelah seluruh retry gagal | Mengembalikan hasil fallback bertanda `fallback_activated = true` & `source_type = "fallback"` | *Belum diuji* | Pending |
| **T-RF-05** | Kesalahan input permanen (`InvalidReceiptFileError`) | Langsung gagal tanpa menjalankan retry | *Belum diuji* | Pending |

---

## 7. Pengujian Materi 9 — WebSocket & Real-Time Monitoring (2 Klien)

| ID | Skenario Pengujian | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **T-WS-01** | Buka `/monitoring` pada Tab/Browser 1 dan Tab/Browser 2 | `online_count` naik dari 1 menjadi 2 di kedua klien | *Belum diuji* | Pending |
| **T-WS-02** | Tutup salah satu tab | `online_count` turun dari 2 menjadi 1 dan event `client_disconnected` muncul | *Belum diuji* | Pending |
| **T-WS-03** | Tunggu 5 detik | Kedua klien menerima `server_update` otomatis setiap 5 detik dengan timestamp & riwayat pesan | *Belum diuji* | Pending |

---

## 8. Pengujian Materi 10 — CSR, SSR & Lighthouse (Fast 3G)

| Halaman | FCP (Fast 3G) | LCP (Fast 3G) | Performance Score | Status |
| :--- | :--- | :--- | :--- | :--- |
| `/csr` | *Belum diuji* | *Belum diuji* | *Belum diuji* | Pending |
| `/ssr` | *Belum diuji* | *Belum diuji* | *Belum diuji* | Pending |

*Catatan:* Kedua halaman wajib menampilkan data ringkasan dashboard yang sebanding agar perbandingan Lighthouse adil dan objektif.
