# USE CASE & ALUR PROSES BISNIS — STRUKIN

**Nama Aplikasi:** StrukIn  
**Dokumen:** Use Case Specification & Business Process Flows  
**Versi:** 1.0 (Final Fase 1)  

---

## 1. Daftar Aktor

| Aktor | Tipe | Deskripsi |
| :--- | :--- | :--- |
| **Pengguna (`User`)** | Aktor Utama (Manusia) | Pengguna terdaftar yang mengelola pencatatan pengeluaran pribadinya melalui aplikasi web StrukIn. |
| **Sistem (`System`)** | Aktor Sistem (Internal) | Layanan backend FastAPI, worker pemrosesan OCR/AI/Evaluator, database PostgreSQL, dan server WebSocket Node.js yang memproses, memvalidasi, mencatat audit log, dan mengirim pembaruan real-time. |

---

## 2. Diagram Use Case (Konseptual)

```text
+-------------------------------------------------------------------+
|                             STRUKIN                               |
|                                                                   |
|   (UC-01) Registrasi & Login                                      |
|   (UC-02) Upload & Scan Foto Struk  ---> <<include>> OCR & AI     |
|                                     ---> <<extend>>  Retry/Fallback|
|   (UC-03) Review & Koreksi Hasil Ekstraksi                        |
|   (UC-04) Konfirmasi & Simpan Transaksi                           |
|   (UC-05) Kelola Transaksi (CRUD Manual)                          |
|   (UC-06) Kelola Kategori Pengeluaran                             |
|   (UC-07) Lihat Dashboard & Laporan Periode                       |
|   (UC-08) Lihat Audit Log Aktivitas                               |
|   (UC-09) Pantau Monitoring Real-Time (/monitoring)               |
|   (UC-10) Bandingkan Halaman CSR (/csr) & SSR (/ssr)              |
|                                                                   |
+-------------------------------------------------------------------+
     ^                                                   ^
     |                                                   |
 [Pengguna]                                          [Sistem]
```

---

## 3. Spesifikasi Use Case Utama

### UC-01: Registrasi dan Login
- **Aktor:** Pengguna
- **Pra-kondisi:** Pengguna berada di halaman `/login` atau `/register`.
- **Skenario Utama:**
  1. Pengguna mengisi nama, email, dan password untuk registrasi (atau email & password untuk login).
  2. Sistem memvalidasi format input dengan Pydantic.
  3. Untuk registrasi, sistem melakukan *hashing* password dan menyimpan user ke tabel `users`.
  4. Untuk login, sistem memverifikasi hash password dan mengembalikan token autentikasi.
  5. Sistem mencatat aktivitas ke audit log.
- **Skenario Alternatif:** Email sudah terdaftar (HTTP 409/400) atau kredensial salah (HTTP 401) → sistem menampilkan pesan error aman tanpa membocorkan detail internal.

### UC-02: Upload dan Pemrosesan Foto Struk
- **Aktor:** Pengguna, Sistem
- **Pra-kondisi:** Pengguna sudah login.
- **Skenario Utama:**
  1. Pengguna memilih file foto struk (JPG/PNG) di halaman upload.
  2. Frontend mengirim file ke `POST /api/receipts/upload`.
  3. Backend memvalidasi ekstensi, MIME type, dan ukuran file; menyimpan file ke storage lokal dengan nama aman; mencatat record di tabel `receipts` (status: `uploaded`).
  4. Sistem menjalankan `IOCRProvider` untuk membaca teks mentah (status: `ocr_processing` → `ocr_completed`).
  5. Sistem menjalankan `IReceiptExtractor` untuk menyusun JSON terstruktur (status: `ai_extracting`).
  6. Sistem menjalankan `IAIEvaluator` (`MockAIEvaluator`) untuk menghasilkan `GradingSummary` (status: `evaluating` → `waiting_for_review`).
  7. Sistem mengembalikan hasil ekstraksi, teks OCR, status, `source_type`, dan `GradingSummary` ke frontend.
- **Skenario Alternatif:**
  - File tidak valid → sistem langsung menolak (HTTP 400/422) **tanpa retry**.
  - Layanan OCR/AI gagal sementara → sistem menjalankan mekanisme **retry (exponential backoff, maks 3x)**.
  - Seluruh retry gagal → sistem mengaktifkan **fallback** bertanda (`source_type = fallback`, `processing_status = fallback_used`) dan tetap mengembalikan kerangka data agar pengguna tetap bisa mengisi manual.

### UC-03 & UC-04: Review, Koreksi, dan Konfirmasi Simpan Transaksi
- **Aktor:** Pengguna, Sistem
- **Pra-kondisi:** Struk berstatus `waiting_for_review` atau `fallback_used`.
- **Skenario Utama:**
  1. Frontend menampilkan preview/info struk beserta form hasil ekstraksi (nama toko, tanggal, daftar item, kuantitas, harga satuan, subtotal, total, kategori, serta badge `GradingSummary` dan penanda sumber `actual`/`mock`/`fallback`).
  2. Pengguna memeriksa dan mengoreksi field yang kurang tepat atau menambahkan item yang terlewat.
  3. Pengguna menekan tombol **Simpan Transaksi** (`POST /api/receipts/{receipt_id}/confirm`).
  4. Backend memvalidasi aturan bisnis (kuantitas & harga ≥ 0, hitung ulang subtotal & total secara deterministik, cek kepemilikan struk).
  5. Backend menyimpan transaksi ke `transactions` dan `transaction_items`, memperbarui status struk menjadi `saved`, dan mencatat audit log.

### UC-05: Kelola Transaksi (CRUD Manual)
- **Aktor:** Pengguna
- **Pra-kondisi:** Pengguna sudah login.
- **Skenario Utama:**
  - **Create:** Pengguna dapat membuat transaksi baru secara manual tanpa foto struk (`POST /api/transactions`).
  - **Read:** Pengguna melihat daftar transaksi (`GET /api/transactions`) dengan filter bulan, tahun, atau kategori, serta detail item (`GET /api/transactions/{id}`).
  - **Update:** Pengguna mengubah detail transaksi atau item (`PUT/PATCH /api/transactions/{id}`).
  - **Delete:** Pengguna menghapus transaksi setelah konfirmasi (`DELETE /api/transactions/{id}`).
- **Aturan Keamanan:** Setiap operasi memeriksa `transaction.user_id == current_user.id`. Jika milik orang lain atau tidak ada, backend mengembalikan error domain yang sesuai.

### UC-06: Kelola Kategori Pengeluaran
- **Aktor:** Pengguna
- **Skenario Utama:** Pengguna melihat daftar kategori bawaan & miliknya (`GET /api/categories`), menambah kategori baru (`POST /api/categories`), mengubah nama/deskripsi (`PUT /api/categories/{id}`), atau menghapus kategori yang tidak sedang dipakai oleh transaksi (`DELETE /api/categories/{id}`).

### UC-07: Lihat Dashboard dan Laporan Periode
- **Aktor:** Pengguna, Sistem
- **Skenario Utama:**
  1. Pengguna membuka halaman Dashboard atau Laporan dan memilih filter periode (bulan & tahun).
  2. Backend menjalankan query agregasi deterministik pada PostgreSQL untuk menghitung total pengeluaran, jumlah transaksi, rata-rata transaksi, total per kategori, dan tren harian/bulanan.
  3. Frontend menampilkan kartu ringkasan, grafik kategori/tren, dan tabel ringkasan laporan.

### UC-08: Lihat Audit Log Aktivitas
- **Aktor:** Pengguna, Sistem
- **Skenario Utama:**
  - Setiap request/aktivitas penting dicatat ke `MemoryLogTracker` (menghitung total request, frekuensi per status code, daftar endpoint per status, himpunan IP unik) dan disimpan permanen ke tabel `audit_logs`.
  - Endpoint `GET /api/audit-logs` menampilkan ringkasan statistik memori maupun riwayat log aktivitas pengguna yang aman (tanpa password/token).

### UC-09: Pantau Monitoring Real-Time (`/monitoring`)
- **Aktor:** Pengguna, Sistem (Node.js Socket.IO Server)
- **Skenario Utama:**
  1. Pengguna membuka halaman `/monitoring`.
  2. Browser terhubung ke server WebSocket Node.js + Socket.IO.
  3. Server memperbarui dan menyiarkan `online_count` ke semua klien saat ada klien bergabung (`client_connected`) atau terputus (`client_disconnected`).
  4. Server mengirim push berkala setiap 5 detik (`server_update`) berisi timestamp dan pesan status.
  5. Halaman `/monitoring` menampilkan status koneksi, jumlah klien online, timestamp terbaru, dan riwayat pesan yang masuk.

### UC-10: Halaman Pembanding CSR (`/csr`) dan SSR (`/ssr`)
- **Aktor:** Pengguna / Penguji Lighthouse
- **Skenario Utama:**
  - `/csr`: Server mengirim shell HTML awal; browser menampilkan *loading state* sambil mengambil data ringkasan dashboard dari API via JavaScript, lalu merender data (atau *error state* jika gagal).
  - `/ssr`: Server Next.js mengambil data ringkasan dashboard sebelum mengirim HTML ke browser sehingga konten utama sudah langsung ada pada HTML awal.
  - Kedua halaman menampilkan informasi yang sebanding untuk diukur secara adil menggunakan Lighthouse (Fast 3G: FCP, LCP, Performance Score).

---

## 4. Alur Proses Bisnis Utama (Ringkasan)

### 4.1 Alur Scan Struk hingga Tersimpan
```text
[Upload Foto] -> [Validasi File] -> [OCR (Retry/Fallback)]
      -> [AI Extractor (Retry/Fallback)] -> [AI Evaluator (GradingSummary)]
      -> [Form Review & Koreksi User] -> [Validasi & Hitung Ulang Backend]
      -> [Simpan PostgreSQL] -> [Catat Audit Log] -> [Update Dashboard]
```

### 4.2 Transisi Status Pemrosesan Struk
1. `uploaded` — File valid dan tersimpan di storage lokal.
2. `ocr_processing` — OCR sedang membaca teks dari gambar.
3. `ocr_completed` — Teks mentah berhasil diperoleh.
4. `ai_extracting` — AI Extractor sedang menyusun struktur JSON.
5. `evaluating` — AI Evaluator sedang menilai kelengkapan hasil.
6. `waiting_for_review` — Hasil siap diperiksa dan dikoreksi pengguna.
7. `fallback_used` — Retry gagal seluruhnya; hasil fallback bertanda siap diperiksa pengguna.
8. `saved` — Pengguna menyetujui dan transaksi tersimpan ke database.
9. `failed` — Gagal permanen (misal file tidak valid atau error fatal sebelum fallback).
