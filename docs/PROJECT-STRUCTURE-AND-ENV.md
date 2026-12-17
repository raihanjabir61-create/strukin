# RENCANA STRUKTUR PROYEK, LINGKUNGAN, GIT & MIGRATION — STRUKIN

**Versi:** 1.0 (Final Fase 3)  

---

## 1. Struktur Folder Final

```text
Project Pemlan/
|-- .github/
|   |-- workflows/
|       |-- ci.yml
|-- backend/
|   |-- alembic/
|   |   |-- versions/
|   |   |-- env.py
|   |-- app/
|   |   |-- presentation/
|   |   |   |-- routes/
|   |   |   |   |-- auth_routes.py
|   |   |   |   |-- receipt_routes.py
|   |   |   |   |-- transaction_routes.py
|   |   |   |   |-- category_routes.py
|   |   |   |   |-- dashboard_routes.py
|   |   |   |   |-- audit_routes.py
|   |   |   |-- dependencies.py
|   |   |   |-- exception_handlers.py
|   |   |-- business_logic/
|   |   |   |-- interfaces/
|   |   |   |   |-- ocr_provider.py
|   |   |   |   |-- receipt_extractor.py
|   |   |   |   |-- ai_evaluator.py
|   |   |   |   |-- log_tracker.py
|   |   |   |   |-- repositories.py
|   |   |   |-- services/
|   |   |   |   |-- auth_service.py
|   |   |   |   |-- receipt_service.py
|   |   |   |   |-- transaction_service.py
|   |   |   |   |-- category_service.py
|   |   |   |   |-- report_service.py
|   |   |   |   |-- audit_service.py
|   |   |   |-- exceptions.py
|   |   |-- data_access/
|   |   |   |-- repositories/
|   |   |       |-- user_repository.py
|   |   |       |-- receipt_repository.py
|   |   |       |-- transaction_repository.py
|   |   |       |-- category_repository.py
|   |   |       |-- audit_log_repository.py
|   |   |-- models/
|   |   |   |-- entities.py
|   |   |-- schemas/
|   |   |   |-- auth.py
|   |   |   |-- receipt.py
|   |   |   |-- transaction.py
|   |   |   |-- category.py
|   |   |   |-- dashboard.py
|   |   |   |-- audit.py
|   |   |-- database/
|   |   |   |-- session.py
|   |   |   |-- seed.py
|   |   |-- audit_log/
|   |   |   |-- memory_tracker.py
|   |   |-- ai_evaluator/
|   |   |   |-- mock_evaluator.py
|   |   |   |-- strict_evaluator.py
|   |   |-- receipt_processing/
|   |   |   |-- tesseract_ocr.py
|   |   |   |-- mock_ocr.py
|   |   |   |-- rule_extractor.py
|   |   |   |-- mock_extractor.py
|   |   |-- retry_fallback/
|   |   |   |-- retry_executor.py
|   |   |-- config.py
|   |   |-- main.py
|   |-- tests/
|   |-- alembic.ini
|   |-- requirements.txt
|   |-- pytest.ini
|-- frontend/
|   |-- app/
|   |   |-- (auth)/
|   |   |   |-- login/page.tsx
|   |   |   |-- register/page.tsx
|   |   |-- dashboard/page.tsx
|   |   |-- receipts/
|   |   |   |-- upload/page.tsx
|   |   |   |-- [id]/review/page.tsx
|   |   |-- transactions/
|   |   |   |-- page.tsx
|   |   |   |-- [id]/page.tsx
|   |   |-- reports/page.tsx
|   |   |-- monitoring/page.tsx
|   |   |-- csr/page.tsx
|   |   |-- ssr/page.tsx
|   |-- components/
|   |-- lib/
|   |-- services/
|   |-- types/
|   |-- package.json
|-- websocket-server/
|   |-- src/
|   |   |-- server.js
|   |-- package.json
|-- storage/
|   |-- receipts/
|-- logs/
|-- docs/
|   |-- PRD.md
|   |-- USE-CASE.md
|   |-- ARCHITECTURE.md
|   |-- ERD.md
|   |-- CLASS-DIAGRAM.md
|   |-- API-DOCUMENTATION.md
|   |-- PROJECT-STRUCTURE-AND-ENV.md
|   |-- TEST-PLAN.md
|-- .env.example
|-- .gitignore
|-- README.md
```

---

## 2. Daftar Dependency

### 2.1 Backend (`backend/requirements.txt`)
- `fastapi` — Framework REST API & OpenAPI (`/docs`)
- `uvicorn[standard]` — ASGI server lokal
- `pydantic` & `pydantic-settings` & `email-validator` — Validasi request/response & konfigurasi
- `sqlalchemy` — ORM untuk PostgreSQL
- `alembic` — Database schema migration
- `psycopg2-binary` — Driver PostgreSQL
- `python-dotenv` — Memuat `.env` (Materi 3)
- `python-multipart` — Upload file foto struk
- `passlib[bcrypt]` & `bcrypt` — Password hashing
- `PyJWT` — Token autentikasi sederhana
- `pytesseract` & `Pillow` — Integrasi Tesseract OCR & validasi gambar
- `pytest` & `httpx` — Pengujian otomatis backend & API TestClient
- `ruff` — Linter Python untuk GitHub Actions CI

### 2.2 WebSocket Server (`websocket-server/package.json`)
- `socket.io` — Server WebSocket/Socket.IO (Materi 9)
- `dotenv` — Membaca port & CORS origin dari `.env`
- `nodemon` *(devDependency)* — Hot reload lokal

### 2.3 Frontend (`frontend/package.json`)
- `next`, `react`, `react-dom` — Framework Next.js (CSR `/csr` & SSR `/ssr`)
- `typescript`, `@types/react`, `@types/node` — Type safety
- `tailwindcss` — Styling UI
- `socket.io-client` — Koneksi ke Node.js Socket.IO server di `/monitoring`
- `vitest`, `@testing-library/react`, `@testing-library/jest-dom` *(devDependencies)* — Pengujian unit komponen frontend

---

## 3. Rancangan Environment Variable (`.env.example`)

```env
# --- Aplikasi & Keamanan ---
APP_ENV=development
SECRET_TOKEN=change-this-secret-token-for-local-dev
ACCESS_TOKEN_EXPIRE_MINUTES=120
CORS_ORIGINS=http://localhost:3000

# --- Database PostgreSQL ---
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/strukin_db

# --- OCR & AI Provider ---
OCR_PROVIDER=mock        # pilihan: tesseract | mock
EXTRACTOR_PROVIDER=rule  # pilihan: rule | mock
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe

# --- Storage & Logging ---
UPLOAD_DIR=storage/receipts
MAX_UPLOAD_SIZE_MB=5
LOG_DIR=logs

# --- WebSocket Server (Node.js) ---
WS_PORT=4000
WS_CORS_ORIGIN=http://localhost:3000

# --- Frontend ---
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=http://localhost:4000
```

*Catatan Materi 3:* `.env` wajib masuk `.gitignore`. Aplikasi membaca `SECRET_TOKEN` via `python-dotenv` tanpa pernah mencetak nilai rahasia tersebut ke console, response API, maupun audit log.

---

## 4. Rencana Git Workflow (Materi 3)
1. Inisialisasi repository (`git init -b main`) dan buat `.gitignore` (melindungi `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `node_modules/`, `dist/`, `build/`, `storage/receipts/*`, `logs/*`).
2. Commit awal pada `main`: dokumentasi perencanaan + `.gitignore` + `.env.example`.
3. Branch wajib sesuai soal:
   - `feat/database` — Konfigurasi PostgreSQL, SQLAlchemy models, Alembic migration, seed kategori.
   - `feat/audit-log` — `LogEntry` (`namedtuple`), `ILogTracker`, `MemoryLogTracker`, `AuditLogRepository` → **merge ke `main` dengan `--no-ff`** dan buat tag **`v1.0.0`** (atau tag final setelah seluruh fitur inti terintegrasi).
   - `feat/authentication` — Registrasi, login, password hashing, JWT guard.
   - `feat/receipt-processing` — Upload, OCR/AI adapters, `MockAIEvaluator`, `RetryExecutor` + fallback, confirm transaksi.
   - `feat/api` — CRUD transaksi, kategori, dashboard & laporan.
   - `feat/websocket` — Node.js Socket.IO server & halaman `/monitoring`.
   - `feat/csr-ssr` — Halaman `/csr`, `/ssr`, dan komponen frontend utama.
4. Setiap merge penting ke `main` menggunakan `git merge --no-ff <branch>` agar riwayat graf branch terlihat jelas untuk bukti screenshot.

---

## 5. Rencana Migration (Alembic)
1. Inisialisasi `alembic` di dalam folder `backend/`.
2. Konfigurasi `alembic/env.py` agar membaca `DATABASE_URL` dari `.env` (`python-dotenv`).
3. Buat migrasi awal (`alembic revision --autogenerate -m "initial_schema"`) untuk 6 tabel: `users`, `categories`, `receipts`, `transactions`, `transaction_items`, `audit_logs`.
4. Jalankan `alembic upgrade head` dan seed 7 kategori awal.

---

## 6. Rencana Testing
Detail skenario uji untuk seluruh 10 materi dan fitur inti terdokumentasi di `docs/TEST-PLAN.md`. Ringkasnya:
- **Backend (Pytest):** Unit test terisolasi (menggunakan SQLite in-memory / test DB + mock adapters) untuk SOLID, Audit Log, Pydantic validation, Business rules, Retry/Fallback 4 skenario, AI Evaluator, CRUD & isolasi `user_id`.
- **Database:** Pengujian nyata terhadap PostgreSQL (insert, select, update, delete, FK constraint, 404, 422).
- **WebSocket:** Pengujian dengan 2 klien browser secara bersamaan.
- **CSR/SSR:** Pengujian Lighthouse pada mode *Fast 3G* di Chrome DevTools.
