# StrukIn — Foto Struk, Jadi Laporan Keuangan

**Judul Proyek:** Pengembangan Aplikasi Web StrukIn untuk Pencatatan dan Monitoring Pengeluaran Otomatis Berbasis OCR dan Artificial Intelligence  
**Konteks:** Final Project Pemrograman Lanjut  

---

## 1. Deskripsi Singkat
StrukIn adalah aplikasi web pencatatan pengeluaran pribadi berbasis foto struk belanja. Pengguna mengunggah foto struk, sistem membaca teks melalui OCR (`IOCRProvider`), mengekstraksi data terstruktur (`IReceiptExtractor`), dan mengevaluasi kelengkapan hasil (`IAIEvaluator` / `MockAIEvaluator`). Pengguna memeriksa dan mengoreksi hasil ekstraksi sebelum menyimpannya ke PostgreSQL.

Seluruh perhitungan keuangan (subtotal, total, ringkasan dashboard, dan laporan periode) dilakukan secara deterministik di backend/database menggunakan tipe `Numeric/Decimal`.

---

## 2. Teknologi yang Digunakan
- **Backend REST API:** Python, FastAPI, Pydantic, SQLAlchemy ORM, Alembic
- **Database Relasional:** PostgreSQL (6 tabel: `users`, `receipts`, `categories`, `transactions`, `transaction_items`, `audit_logs`)
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS
- **WebSocket Real-Time Server:** Node.js + Socket.IO (terpisah dari FastAPI)
- **OCR & AI Adapters:** SmartLocalOCR (`OCR_PROVIDER=auto`: RapidOCR + Tesseract + OpenCV perspective warp) / Gemini Vision API (`OCR_PROVIDER=gemini`) / RapidOCR (`OCR_PROVIDER=rapidocr`) / Tesseract OCR (`OCR_PROVIDER=tesseract`) / `MockOCRProvider` (`OCR_PROVIDER=mock`), `RuleBasedReceiptExtractor` / `MockReceiptExtractor`, `MockAIEvaluator`
- **Testing & CI:** Pytest, Vitest, Ruff, GitHub Actions

---

## 3. Persyaratan Lokal
- Python 3.11+ (teruji pada Python 3.14.4)
- Node.js 20+ & npm (teruji pada Node v25.9.0)
- PostgreSQL 15+ berjalan di `localhost:5432`
- *(Opsional untuk mode OCR nyata)* Tesseract OCR terpasang di Windows

---

## 4. Instalasi & Konfigurasi Environment

1. **Salin file environment:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Sesuaikan `DATABASE_URL` (username/password PostgreSQL lokal Anda) dan `SECRET_TOKEN` pada `.env`. Jangan pernah commit `.env` ke Git.

2. **Setup Backend (Python):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip.exe install -r backend\requirements.txt
   ```

3. **Jalankan Migrasi Database (Alembic):**
   Pastikan database `strukin_db` sudah dibuat di PostgreSQL, lalu jalankan:
   ```powershell
   cd backend
   ..\.venv\Scripts\alembic.exe upgrade head
   ```

4. **Setup WebSocket Server & Frontend:**
   ```powershell
   cd websocket-server
   npm install

   cd ..\frontend
   npm install
   ```

---

## 5. Cara Menjalankan Aplikasi Secara Lokal

Buka 3 terminal terpisah:

1. **Terminal 1 — FastAPI Backend (port 8000):**
   ```powershell
   cd backend
   ..\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
   ```
   Swagger/OpenAPI UI tersedia di: `http://localhost:8000/docs`

2. **Terminal 2 — Node.js Socket.IO Server (port 4000):**
   ```powershell
   cd websocket-server
   npm start
   ```

3. **Terminal 3 — Next.js Frontend (port 3000):**
   ```powershell
   cd frontend
   npm run dev
   ```
   Buka `http://localhost:3000` (atau `/monitoring`, `/csr`, `/ssr`).

---

## 6. Cara Menjalankan Pengujian

- **Backend (Pytest & Ruff):**
  ```powershell
  cd backend
  ..\.venv\Scripts\ruff.exe check app tests
  ..\.venv\Scripts\pytest.exe -v
  ```

- **Frontend (Vitest & Build):**
  ```powershell
  cd frontend
  npm test
  npm run build
  ```

---

## 7. Dokumentasi Lengkap
- [PRD.md](docs/PRD.md)
- [USE-CASE.md](docs/USE-CASE.md)
- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ERD.md](docs/ERD.md)
- [CLASS-DIAGRAM.md](docs/CLASS-DIAGRAM.md)
- [API-DOCUMENTATION.md](docs/API-DOCUMENTATION.md)
- [PROJECT-STRUCTURE-AND-ENV.md](docs/PROJECT-STRUCTURE-AND-ENV.md)
- [TEST-PLAN.md](docs/TEST-PLAN.md)
