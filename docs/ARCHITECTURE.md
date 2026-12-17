# ARCHITECTURE & SYSTEM DESIGN — STRUKIN

**Nama Aplikasi:** StrukIn  
**Versi:** 1.0 (Final Fase 2)  

---

## 1. Gambaran Umum Arsitektur
StrukIn menggunakan arsitektur **decoupled client-server** dengan dua layanan backend yang memiliki tanggung jawab terpisah:
1. **FastAPI Backend (Python):** Menangani seluruh logika bisnis, autentikasi, validasi Pydantic, pemrosesan struk (OCR, AI Extractor, AI Evaluator, Retry & Fallback), CRUD transaksi/kategori, audit log, dan akses PostgreSQL melalui SQLAlchemy ORM.
2. **WebSocket Server (Node.js + Socket.IO):** Layanan real-time terpisah (sesuai ketentuan Materi 9) yang mengelola koneksi klien, menghitung `online_count`, mengirim pembaruan berkala setiap 5 detik (`server_update`), dan menyiarkan event monitoring.
3. **Next.js Frontend (TypeScript + Tailwind CSS):** Antarmuka pengguna yang mendukung *Client-Side Rendering* (`/csr`), *Server-Side Rendering* (`/ssr`), serta komunikasi ke FastAPI (REST API) dan Node.js (Socket.IO).

---

## 2. Diagram Arsitektur Logis

```mermaid
flowchart TB
    User(["Pengguna (Browser)"])

    subgraph Frontend["Next.js Frontend (TypeScript + Tailwind)"]
        Pages["Halaman UI: Login, Dashboard, Upload, Review, Transactions, Reports"]
        CSR["/csr (Client-Side Rendering)"]
        SSR["/ssr (Server-Side Rendering)"]
        Mon["/monitoring (Socket.IO Client)"]
    end

    subgraph Backend["FastAPI Backend (Python - Layered Architecture)"]
        Pres["Presentation Layer: Routes, Auth Guard, Exception Handlers, Pydantic"]
        Biz["Business Logic Layer: ReceiptService, TransactionService, ReportService, Retry/Fallback"]
        Adapters["Adapters & Interfaces: IOCRProvider, IReceiptExtractor, IAIEvaluator, ILogTracker"]
        Data["Data Access Layer: SQLAlchemy Repositories"]
    end

    subgraph WS["Node.js WebSocket Server"]
        SocketIO["Socket.IO Server (online_count, setInterval 5s push, events)"]
    end

    DB[("PostgreSQL Database")]
    Storage[("Local Storage: storage/receipts/")]

    User --> Frontend
    Pages -->|HTTP REST + JWT| Pres
    CSR -->|Client Fetch| Pres
    SSR -->|Server Fetch| Pres
    Mon -->|WebSocket| SocketIO

    Pres --> Biz
    Biz --> Adapters
    Biz --> Data
    Biz -->|Simpan/Baca Gambar| Storage
    Data -->|SQLAlchemy ORM| DB
    Biz -.->|Optional HTTP Emit| SocketIO
```

---

## 3. Layered Architecture (Backend FastAPI)

| Layer | Folder / Modul | Tanggung Jawab |
| :--- | :--- | :--- |
| **Presentation Layer** | `app/presentation/` | Menerima HTTP request, validasi skema Pydantic, memeriksa token user, memanggil service, dan memetakan *domain exception* menjadi HTTP status code yang tepat (`400`, `401`, `403`, `404`, `422`, `500`). |
| **Business Logic Layer** | `app/business_logic/` | Mengorkestrasi alur scan struk, validasi aturan bisnis (harga/kuantitas tidak negatif, hitung ulang subtotal/total secara deterministik, cek kepemilikan `user_id`), retry/fallback, dan evaluasi AI. |
| **Data Access Layer** | `app/data_access/` | Mengabstraksikan query SQLAlchemy ke PostgreSQL (`UserRepository`, `ReceiptRepository`, `TransactionRepository`, `CategoryRepository`, `AuditLogRepository`). |

---

## 4. Alur Upload & Pemrosesan Struk (Data Flow)

```mermaid
flowchart TD
    A["Upload Foto Struk (POST /api/receipts/upload)"] --> B{"Validasi File: Ekstensi, MIME, Ukuran"}
    B -- Tidak Valid --> B1["Throw InvalidReceiptFileError (HTTP 400/422, Tanpa Retry)"]
    B -- Valid --> C["Simpan ke storage/receipts/ & DB status='uploaded'"]
    C --> D["Jalankan OCR via IOCRProvider (+ Retry maks 3x)"]
    D -- Gagal semua retry --> D1["Aktifkan Fallback OCR & tandai source_type='fallback'"]
    D -- Berhasil --> E["Jalankan AI Extractor via IReceiptExtractor (+ Retry maks 3x)"]
    D1 --> E
    E -- Gagal semua retry --> E1["Aktifkan Fallback Extractor & tandai source_type='fallback'"]
    E -- Berhasil --> F["Jalankan IAIEvaluator (MockAIEvaluator) -> GradingSummary"]
    E1 --> F
    F --> G["Update status='waiting_for_review' / 'fallback_used'"]
    G --> H["Frontend Tampilkan Form Review & Koreksi Pengguna"]
    H --> I["User Konfirmasi (POST /api/receipts/{id}/confirm)"]
    I --> J["Backend Hitung Ulang Subtotal/Total & Simpan Transaksi ke PostgreSQL"]
```

---

## 5. Sequence Diagram: Scan Struk hingga Simpan Transaksi

```mermaid
sequenceDiagram
    actor U as Pengguna
    participant FE as Next.js Frontend
    participant API as FastAPI Presentation
    participant SVC as ReceiptProcessingService
    participant RF as Retry & Fallback Wrapper
    participant OCR as IOCRProvider
    participant EXT as IReceiptExtractor
    participant EVAL as IAIEvaluator
    participant DB as PostgreSQL

    U->>FE: Pilih foto struk & klik Upload
    FE->>API: POST /api/receipts/upload (multipart)
    API->>SVC: process_upload(user_id, file)
    SVC->>SVC: Validasi ekstensi, MIME, ukuran
    SVC->>DB: Insert receipt (status: uploaded)
    SVC->>RF: execute_with_retry(OCR)
    RF->>OCR: extract_text(image_path)
    OCR-->>RF: raw_ocr_text
    SVC->>RF: execute_with_retry(AI Extractor)
    RF->>EXT: extract_receipt_data(raw_ocr_text)
    EXT-->>RF: structured_draft
    SVC->>EVAL: evaluate(structured_draft)
    EVAL-->>SVC: GradingSummary (grade, similarity_score, notes)
    SVC->>DB: Update receipt (status: waiting_for_review / fallback_used)
    SVC-->>API: ReceiptExtractionResult
    API-->>FE: HTTP 201 Created + Hasil Ekstraksi

    U->>FE: Periksa & koreksi item/harga/kategori, klik Simpan
    FE->>API: POST /api/receipts/{id}/confirm
    API->>SVC: confirm_receipt(user_id, receipt_id, payload)
    SVC->>SVC: Cek kepemilikan, validasi >= 0, hitung ulang subtotal & total
    SVC->>DB: Insert transactions + transaction_items, update receipt='saved'
    SVC-->>API: TransactionResponse
    API-->>FE: HTTP 201 Created
```

---

## 6. Desain Server WebSocket (Node.js + Socket.IO)

Server berjalan terpisah (default port `4000`, dikonfigurasi via `.env`) menggunakan `http` + `socket.io`.

### 6.1 Daftar Event

| Event | Arah | Payload Contoh | Keterangan |
| :--- | :--- | :--- | :--- |
| `connection` | Client → Server | - | Klien terhubung; server menambah `onlineCount` dan menyiarkan `client_connected` & `online_count`. |
| `disconnect` | Client → Server | - | Klien terputus; server mengurangi `onlineCount` dan menyiarkan `client_disconnected` & `online_count`. |
| `online_count` | Server → All | `{ "online_count": 2, "timestamp": "2026-12-18T00:00:00Z" }` | Pembaruan jumlah klien yang sedang aktif. |
| `client_connected` | Server → All | `{ "event": "client_connected", "client_id": "...", "online_count": 2, "timestamp": "..." }` | Log aktivitas koneksi baru. |
| `client_disconnected` | Server → All | `{ "event": "client_disconnected", "client_id": "...", "online_count": 1, "timestamp": "..." }` | Log aktivitas klien terputus. |
| `server_update` | Server → All | `{ "event": "server_update", "timestamp": "...", "online_count": 2, "message": "Monitoring StrukIn aktif" }` | Dikirim otomatis setiap **5000 ms (5 detik)** via `setInterval`. |
| `receipt_processing_update` | Server → All | `{ "event": "receipt_processing_update", "receipt_id": 12, "status": "waiting_for_review", "timestamp": "..." }` | Event opsional saat pemrosesan struk berubah status. |

### 6.2 Aturan Lifecycle
- `setInterval` dimulai saat server boot untuk memancarkan `server_update` setiap 5 detik.
- Saat menerima sinyal `SIGINT` / `SIGTERM`, server wajib memanggil `clearInterval` sebelum menutup koneksi.

---

## 7. Desain Retry, Exponential Backoff & Fallback (Materi 8)
- **Kondisi Retry:** Hanya untuk kegagalan sementara (misal `TransientServiceError` / timeout OCR atau AI Extractor). Kesalahan input seperti `InvalidReceiptFileError` **tidak di-retry**.
- **Konfigurasi Retry:** Maksimal **3 kali retry** setelah percobaan awal (total maksimal 4 percobaan), dengan jeda bertahap: misalnya `0.5s`, `1.0s`, `2.0s` (`base_delay * 2^(attempt-1)`).
- **Fallback:** Jika seluruh percobaan gagal, jalankan fungsi fallback lokal/simulasi dan tandai `source_type = "fallback"` serta `fallback_activated = true`.
- **Structured JSON Log:** Setiap percobaan mencatat JSON log dengan field minimal:
  `timestamp`, `service_name`, `attempt_number`, `attempt_status`, `error_information`, `fallback_activated`.

---

## 8. Kontrol Keamanan Minimum
1. **Password Hashing:** Menggunakan `passlib` (`bcrypt`) sebelum disimpan ke `users.password_hash`.
2. **Isolasi Kepemilikan Data:** Setiap endpoint detail/update/delete memeriksa `resource.user_id == current_user.id`.
3. **Validasi Upload:** Cek ekstensi (`.jpg`, `.jpeg`, `.png`), MIME type, ukuran maksimal (misal 5 MB), dan rename file menggunakan UUID agar bebas *path traversal*.
4. **SQL Injection:** Menggunakan SQLAlchemy ORM (*parameterized queries*).
5. **Rahasia & CORS:** `SECRET_TOKEN` dan `DATABASE_URL` disimpan di `.env` (diabaikan `.gitignore`), CORS dibatasi ke origin frontend.
6. **Audit Log Aman:** Password, token, dan secret dilarang masuk ke `audit_logs` maupun log file.
