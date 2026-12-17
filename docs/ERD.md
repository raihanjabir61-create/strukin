# ENTITY RELATIONSHIP DIAGRAM (ERD) — STRUKIN

**Database Engine:** PostgreSQL  
**Alasan Pemilihan PostgreSQL:**  
PostgreSQL dipilih karena mendukung integritas relasional (Foreign Key) yang ketat, tipe data `NUMERIC(12, 2)` untuk presisi nilai mata uang tanpa galat *floating-point*, dukungan `JSONB` untuk menyimpan detail audit log secara terstruktur, serta kompatibilitas penuh dengan SQLAlchemy dan Alembic.

---

## 1. Diagram ERD

```mermaid
erDiagram
    USERS ||--o{ RECEIPTS : "mengunggah"
    USERS ||--o{ TRANSACTIONS : "memiliki"
    USERS ||--o{ CATEGORIES : "membuat (opsional)"
    USERS ||--o{ AUDIT_LOGS : "menghasilkan"
    RECEIPTS ||--o| TRANSACTIONS : "dikonfirmasi menjadi"
    CATEGORIES ||--o{ TRANSACTIONS : "mengelompokkan"
    TRANSACTIONS ||--|{ TRANSACTION_ITEMS : "memiliki detail"

    USERS {
        int id PK
        varchar name
        varchar email UK
        varchar password_hash
        timestamp created_at
    }

    RECEIPTS {
        int id PK
        int user_id FK
        varchar image_path
        varchar store_name
        date receipt_date
        text ocr_text
        varchar processing_status
        varchar source_type
        jsonb extracted_payload
        jsonb evaluation_summary
        timestamp created_at
    }

    CATEGORIES {
        int id PK
        int user_id FK "nullable untuk kategori global"
        varchar name
        varchar description
    }

    TRANSACTIONS {
        int id PK
        int user_id FK
        int receipt_id FK "nullable, unique jika ada"
        int category_id FK
        date transaction_date
        varchar store_name
        numeric total_amount "NUMERIC(12,2)"
        text notes
        timestamp created_at
        timestamp updated_at
    }

    TRANSACTION_ITEMS {
        int id PK
        int transaction_id FK
        varchar item_name
        numeric quantity "NUMERIC(10,2)"
        numeric unit_price "NUMERIC(12,2)"
        numeric subtotal "NUMERIC(12,2)"
    }

    AUDIT_LOGS {
        int id PK
        int user_id FK "nullable"
        varchar ip_address
        varchar endpoint
        varchar method
        int status_code
        varchar action
        jsonb details
        timestamp created_at
    }
```

---

## 2. Kamus Data (Data Dictionary)

### 2.1 Tabel `users`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik pengguna |
| `name` | `VARCHAR(100)` | `NOT NULL` | Nama lengkap pengguna |
| `email` | `VARCHAR(255)` | `NOT NULL, UNIQUE` | Email untuk login |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Hash password (bcrypt) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu registrasi |

### 2.2 Tabel `receipts`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik struk |
| `user_id` | `INTEGER` | `FK -> users.id ON DELETE CASCADE, NOT NULL` | Pemilik struk |
| `image_path` | `VARCHAR(500)` | `NOT NULL` | Path relatif file gambar di storage lokal |
| `store_name` | `VARCHAR(150)` | `NULL` | Nama toko hasil ekstraksi |
| `receipt_date` | `DATE` | `NULL` | Tanggal struk hasil ekstraksi |
| `ocr_text` | `TEXT` | `NULL` | Teks mentah hasil OCR |
| `processing_status` | `VARCHAR(50)` | `NOT NULL` | `uploaded`, `ocr_processing`, `waiting_for_review`, `fallback_used`, `saved`, `failed` |
| `source_type` | `VARCHAR(30)` | `NOT NULL` | `actual`, `mock`, atau `fallback` |
| `extracted_payload` | `JSONB` | `NULL` | Draft JSON terstruktur sebelum konfirmasi |
| `evaluation_summary` | `JSONB` | `NULL` | Hasil `GradingSummary` dari `IAIEvaluator` |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu upload |

### 2.3 Tabel `categories`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik kategori |
| `user_id` | `INTEGER` | `FK -> users.id ON DELETE CASCADE, NULL` | `NULL` = kategori bawaan sistem; terisi = kategori custom user |
| `name` | `VARCHAR(100)` | `NOT NULL` | Nama kategori |
| `description` | `VARCHAR(255)` | `NULL` | Deskripsi opsional |

*Kategori bawaan (seed):* `Makanan dan Minuman`, `Kebutuhan Rumah Tangga`, `Kesehatan`, `Transportasi`, `Perawatan Pribadi`, `Hiburan`, `Lainnya`.

### 2.4 Tabel `transactions`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik transaksi |
| `user_id` | `INTEGER` | `FK -> users.id ON DELETE CASCADE, NOT NULL` | Pemilik transaksi |
| `receipt_id` | `INTEGER` | `FK -> receipts.id ON DELETE SET NULL, UNIQUE, NULL` | Referensi ke struk (jika berasal dari scan) |
| `category_id` | `INTEGER` | `FK -> categories.id ON DELETE RESTRICT, NOT NULL` | Kategori transaksi |
| `transaction_date` | `DATE` | `NOT NULL` | Tanggal transaksi |
| `store_name` | `VARCHAR(150)` | `NOT NULL` | Nama toko / merchant |
| `total_amount` | `NUMERIC(12, 2)` | `NOT NULL, CHECK (total_amount >= 0)` | Total transaksi (dihitung deterministik) |
| `notes` | `TEXT` | `NULL` | Catatan opsional |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu dibuat |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu terakhir diubah |

### 2.5 Tabel `transaction_items`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik item |
| `transaction_id` | `INTEGER` | `FK -> transactions.id ON DELETE CASCADE, NOT NULL` | Transaksi induk |
| `item_name` | `VARCHAR(200)` | `NOT NULL` | Nama barang/jasa |
| `quantity` | `NUMERIC(10, 2)` | `NOT NULL, CHECK (quantity > 0)` | Jumlah barang |
| `unit_price` | `NUMERIC(12, 2)` | `NOT NULL, CHECK (unit_price >= 0)` | Harga satuan |
| `subtotal` | `NUMERIC(12, 2)` | `NOT NULL, CHECK (subtotal >= 0)` | `quantity * unit_price` |

### 2.6 Tabel `audit_logs`
| Kolom | Tipe Data | Constraint | Keterangan |
| :--- | :--- | :--- | :--- |
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Identitas unik log |
| `user_id` | `INTEGER` | `FK -> users.id ON DELETE SET NULL, NULL` | Pengguna terkait (jika terautentikasi) |
| `ip_address` | `VARCHAR(45)` | `NOT NULL` | IP address klien |
| `endpoint` | `VARCHAR(255)` | `NOT NULL` | Path endpoint yang diakses |
| `method` | `VARCHAR(10)` | `NOT NULL` | HTTP method (`GET`, `POST`, dll.) |
| `status_code` | `INTEGER` | `NOT NULL` | HTTP status response |
| `action` | `VARCHAR(100)` | `NOT NULL` | Nama aktivitas bisnis |
| `details` | `JSONB` | `NULL` | Detail aman (tanpa password/token) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Timestamp aktivitas |
