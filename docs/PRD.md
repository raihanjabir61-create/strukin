# PRODUCT REQUIREMENTS DOCUMENT (PRD) — STRUKIN

**Nama Aplikasi:** StrukIn  
**Tagline:** Foto Struk, Jadi Laporan Keuangan  
**Judul Proyek:** Pengembangan Aplikasi Web StrukIn untuk Pencatatan dan Monitoring Pengeluaran Otomatis Berbasis OCR dan Artificial Intelligence  
**Konteks:** Final Project Pemrograman Lanjut  
**Versi:** 1.0 (Final Fase 1)  

---

## 1. Latar Belakang
Mencatat pengeluaran harian secara manual sering kali memakan waktu dan rentan terlewat karena pengguna harus memasukkan nama toko, tanggal, daftar barang, harga satuan, kuantitas, serta total transaksi satu per satu. Akibatnya, pengeluaran pribadi tidak tercatat secara konsisten sehingga pengguna kesulitan memantau kategori pengeluaran terbesar dan melihat ringkasan pengeluaran berdasarkan periode tertentu.

**StrukIn** hadir sebagai aplikasi web pencatatan pengeluaran pribadi berbasis foto struk belanja. Sistem membaca teks pada gambar struk menggunakan *Optical Character Recognition* (OCR), mengekstraksi informasi transaksi menggunakan komponen AI (*AI Extractor*) di balik abstraksi adapter, lalu mengevaluasi kelengkapan hasil (*AI Evaluator*). Pengguna tetap memegang kendali penuh untuk memeriksa dan mengoreksi hasil ekstraksi sebelum data disimpan secara permanen ke database relasional.

---

## 2. Permasalahan yang Diselesaikan
1. Pencatatan pengeluaran secara manual membutuhkan waktu dan tenaga.
2. Pengguna harus mengetik detail struk (nama toko, tanggal, item, harga, total) satu per satu.
3. Pencatatan yang tidak konsisten membuat pengeluaran sulit dipantau.
4. Pengguna kesulitan mengidentifikasi kategori pengeluaran terbesar.
5. Pengguna membutuhkan ringkasan dan laporan pengeluaran berdasarkan periode (bulan/tahun).

---

## 3. Tujuan Proyek
1. Membantu pengguna mencatat transaksi pengeluaran dari foto struk belanja secara cepat.
2. Mengurangi input manual melalui integrasi OCR dan ekstraksi terstruktur berbasis AI/adapter.
3. Menyediakan antarmuka pemeriksaan dan koreksi (*human-in-the-loop*) sebelum transaksi disimpan.
4. Menyediakan manajemen transaksi (CRUD), detail item, dan pengelompokan kategori.
5. Menyajikan dashboard ringkasan dan laporan pengeluaran per kategori serta periode dengan perhitungan deterministik di backend/database.
6. Mengimplementasikan seluruh **10 materi praktikum Pemrograman Lanjut** secara nyata, terstruktur, teruji, dan siap didemonstrasikan pada *Oral Code Defense*.

---

## 4. Target Pengguna & Aktor
- **Target Pengguna:** Individu/masyarakat umum yang ingin mencatat dan memantau pengeluaran pribadi dari struk belanja.
- **Model Akun:** Multi-user sederhana (registrasi & login) dengan isolasi data ketat berdasarkan `user_id` di backend.
- **Aktor Sistem:**
  1. **Pengguna (`User`):** Mendaftar, login, mengunggah foto struk, memantau status, memeriksa & mengoreksi hasil ekstraksi, menyimpan transaksi, mengelola transaksi (CRUD) dan kategori, serta melihat dashboard, laporan, dan monitoring real-time.
  2. **Sistem (`System`):** Memvalidasi file, menjalankan OCR, mengekstraksi data, mengevaluasi kelengkapan hasil, menjalankan mekanisme *retry & fallback*, menghitung ringkasan statistik secara deterministik, mencatat *audit log*, dan mengirim pembaruan real-time melalui WebSocket.

---

## 5. Keputusan Arsitektur & Teknologi (Hasil Fase 0)
- **Backend REST API:** Python + FastAPI + Pydantic + SQLAlchemy ORM + Alembic
- **Database Relasional:** PostgreSQL
- **Frontend:** Next.js (App Router) + TypeScript + Tailwind CSS (mendukung CSR `/csr` dan SSR `/ssr`)
- **WebSocket Server:** Node.js + Socket.IO (terpisah dari FastAPI)
- **OCR Provider:** Tesseract OCR lokal (melalui interface `IOCRProvider`, tersedia `MockOCR` untuk testing/fallback)
- **AI Extractor:** Adapter di belakang `IReceiptExtractor` (implementasi awal lokal/rule-based/mock agar berjalan tanpa API key, siap diperluas ke model eksternal)
- **AI Evaluator:** `MockAIEvaluator` di belakang `IAIEvaluator` (menghasilkan `GradingSummary` simulasi)
- **Testing & CI:** Pytest (backend), Vitest/Jest (frontend), Git + GitHub + GitHub Actions
- **Target Eksekusi:** Demonstrasi lokal (Windows) dengan dukungan penuh untuk pengujian otomatis dan Lighthouse audit.

---

## 6. Ruang Lingkup & Batasan

### 6.1 Dalam Ruang Lingkup (In-Scope)
- Registrasi, login, dan isolasi data per pengguna.
- Upload foto struk dengan validasi format (JPG/PNG), ukuran, dan path aman.
- Pipeline OCR → AI Extractor → AI Evaluator dengan *retry* (exponential backoff, maks 3 kali) dan *fallback* bertanda.
- Halaman pemeriksaan dan koreksi hasil ekstraksi sebelum disimpan.
- CRUD transaksi beserta detail item (`transaction_items`) dan pengelolaan kategori.
- Dashboard ringkasan dan laporan pengeluaran bulanan/tahunan (perhitungan deterministik di backend/DB).
- Audit log (`MemoryLogTracker` menggunakan `namedtuple`, `Counter`, `defaultdict`, `set` + persistensi ke tabel `audit_logs`).
- Real-time monitoring (`/monitoring`) dengan Node.js + Socket.IO (online count, timestamp, riwayat pesan, server push tiap 5 detik).
- Halaman pembanding `/csr` dan `/ssr` untuk pengukuran performa Lighthouse (Fast 3G: FCP, LCP, Performance Score).
- Dokumentasi lengkap, pengujian otomatis, dan GitHub Actions CI.

### 6.2 Fitur Tambahan (Opsional jika waktu mencukupi)
- **FR-20:** Ekspor laporan pengeluaran ke format CSV atau PDF.

### 6.3 Di Luar Ruang Lingkup (Out-of-Scope)
- Integrasi rekening bank atau *open banking*.
- Fitur pembayaran, transfer dana, atau dompet digital.
- Sistem perpajakan atau akuntansi bisnis/perusahaan lengkap.
- Rekomendasi investasi atau nasihat keuangan profesional.
- Aplikasi mobile native (Android/iOS).
- Sinkronisasi marketplace atau sistem multi-cabang.

---

## 7. Functional Requirements

| ID | Kebutuhan Fungsional | Prioritas | Keterangan / Keterkaitan Materi |
| :--- | :--- | :--- | :--- |
| **FR-01** | Pengguna dapat registrasi dan login | Wajib | Auth sederhana, password hashing, isolasi `user_id` |
| **FR-02** | Pengguna dapat mengunggah foto struk | Wajib | Multipart upload via REST API |
| **FR-03** | Sistem memvalidasi file yang diunggah | Wajib | Cek ekstensi, MIME type, ukuran maks, sanitasi nama file |
| **FR-04** | Sistem membaca teks struk dengan OCR | Wajib | Interface `IOCRProvider` (`TesseractOCR`, `MockOCR`) |
| **FR-05** | Sistem mengekstraksi data transaksi terstruktur | Wajib | Interface `IReceiptExtractor` + validasi Pydantic |
| **FR-06** | Sistem mengevaluasi kelengkapan hasil ekstraksi | Wajib | Materi 7: `IAIEvaluator`, `MockAIEvaluator`, `GradingSummary` |
| **FR-07** | Pengguna dapat memeriksa dan mengoreksi hasil ekstraksi | Wajib | Human-in-the-loop sebelum simpan transaksi |
| **FR-08** | Pengguna dapat menyimpan hasil sebagai transaksi | Wajib | Simpan ke `transactions` & `transaction_items`, status `saved` |
| **FR-09** | Pengguna dapat melihat daftar dan detail transaksi | Wajib | Filter periode/kategori, cek kepemilikan `user_id` |
| **FR-10** | Pengguna dapat menambah, mengubah, dan menghapus transaksi | Wajib | CRUD transaksi manual & hasil scan + validasi bisnis |
| **FR-11** | Sistem menyediakan pengelolaan kategori pengeluaran | Wajib | Kategori bawaan & custom per user |
| **FR-12** | Dashboard menampilkan ringkasan pengeluaran | Wajib | Total, jumlah transaksi, rata-rata, per kategori, tren |
| **FR-13** | Sistem menghasilkan laporan berdasarkan periode | Wajib | Filter minimal bulan dan tahun |
| **FR-14** | Sistem mencatat aktivitas penting ke audit log | Wajib | Materi 1: `MemoryLogTracker` + tabel `audit_logs` |
| **FR-15** | Sistem menerapkan retry dan fallback layanan | Wajib | Materi 8: Exponential backoff (maks 3x) + JSON log |
| **FR-16** | Sistem menyediakan real-time monitoring via WebSocket | Wajib | Materi 9: Node.js + Socket.IO, push 5 detik, online count |
| **FR-17** | Sistem menyediakan halaman CSR dan SSR | Wajib | Materi 10: `/csr` vs `/ssr` dengan data sebanding |
| **FR-18** | Sistem menyediakan dokumentasi API | Wajib | Materi 6: Swagger/OpenAPI di `/docs` & `API-DOCUMENTATION.md` |
| **FR-19** | Sistem menyediakan pengujian otomatis | Wajib | Pytest (backend) & Vitest/Jest (frontend) |
| **FR-20** | Sistem menyediakan ekspor laporan (CSV/PDF) | Tambahan | Dikerjakan setelah seluruh FR Wajib selesai |

---

## 8. Non-Functional Requirements

| Kategori | Deskripsi Kebutuhan |
| :--- | :--- |
| **Usability** | Antarmuka bersih, responsif, dan alur upload → review → simpan mudah dipahami pengguna. |
| **Reliability** | Kegagalan OCR atau AI Extractor tidak membuat aplikasi crash; sistem menjalankan retry & fallback dengan pesan informatif. |
| **Maintainability** | Backend menerapkan *Layered Architecture* (Presentation, Business Logic, Data Access) dan 5 prinsip SOLID. |
| **Security** | Password di-hash, kepemilikan data dicek di backend, validasi file upload, ORM parameterized query, CORS dibatasi, rahasia di `.env`. |
| **Data Integrity** | Relasi PK/FK terjaga di PostgreSQL; nilai uang menggunakan `Numeric/Decimal`; kuantitas dan harga tidak boleh negatif. |
| **Testability** | Komponen terhubung melalui interface/abstraksi sehingga dapat diuji terpisah menggunakan mock. |
| **Performance** | Query dashboard agregasi dilakukan di database; performa `/csr` dan `/ssr` diukur secara objektif dengan Lighthouse (Fast 3G). |
| **Transparency** | Hasil dari `MockOCR`, `MockAIEvaluator`, atau fallback selalu diberi penanda jelas (`source_type`, `fallback_activated`). |
| **Local Execution** | Seluruh service (PostgreSQL, FastAPI, Node.js Socket.IO, Next.js) dapat dijalankan dan didemonstrasikan secara lokal. |

---

## 9. Acceptance Criteria (Kriteria Penerimaan)
Proyek dinyatakan selesai dan siap didemonstrasikan apabila:
1. Aplikasi dapat dijalankan secara lokal mengikuti panduan di `README.md`.
2. Pengguna dapat registrasi, login, dan datanya terisolasi dari pengguna lain.
3. Upload struk berhasil melewati validasi, OCR, ekstraksi, dan evaluasi (`GradingSummary`).
4. Pengguna dapat mengoreksi hasil ekstraksi sebelum menyimpannya sebagai transaksi.
5. Operasi CRUD transaksi dan kategori berjalan baik dan persisten di PostgreSQL.
6. Dashboard dan laporan menghitung total secara deterministik dari database.
7. Audit log bekerja di memori (`MemoryLogTracker`) maupun tersimpan permanen di database.
8. Lima prinsip SOLID (SRP, OCP, LSP, ISP, DIP) terbukti pada struktur kode dan unit test.
9. Mekanisme retry (exponential backoff) dan fallback lulus 4 skenario uji dan menghasilkan log JSON terstruktur.
10. WebSocket Node.js + Socket.IO lulus uji 2 klien (online count, timestamp, riwayat pesan, push tiap 5 detik).
11. Halaman `/csr` dan `/ssr` menampilkan data sebanding dan telah diukur dengan Lighthouse (Fast 3G) beserta screenshot bukti.
12. Git workflow (branch, `--no-ff` merge, tag `v1.0.0`), GitHub Actions CI, dan seluruh dokumen (`PRD`, `USE-CASE`, `ARCHITECTURE`, `ERD`, `CLASS-DIAGRAM`, `API-DOCUMENTATION`, `TEST-PLAN`, `README`) lengkap.
