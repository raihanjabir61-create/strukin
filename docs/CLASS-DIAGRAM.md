# CLASS DIAGRAM & PEMETAAN PRINSIP SOLID — STRUKIN

**Versi:** 1.0 (Final Fase 2)  

---

## 1. Class Diagram Utama

```mermaid
classDiagram
    %% Audit Log (Materi 1)
    class LogEntry {
        <<namedtuple>>
        +str ip_address
        +str endpoint
        +int status_code
    }
    class ILogTracker {
        <<abstract>>
        +record_log(entry: LogEntry) void*
        +get_frequency_by_status() dict*
    }
    class MemoryLogTracker {
        -list~LogEntry~ _history
        -Counter _status_counts
        -defaultdict~int, list~ _endpoints_by_status
        -set~str~ _unique_ips
        +record_log(entry: LogEntry) void
        +get_frequency_by_status() dict
        +get_summary() dict
    }
    ILogTracker <|-- MemoryLogTracker
    MemoryLogTracker ..> LogEntry : uses

    %% OCR & AI Extractor & AI Evaluator (Materi 2 & 7)
    class IOCRProvider {
        <<abstract>>
        +extract_text(image_path: str) str*
    }
    class TesseractOCRProvider {
        +extract_text(image_path: str) str
    }
    class MockOCRProvider {
        +extract_text(image_path: str) str
    }
    IOCRProvider <|-- TesseractOCRProvider
    IOCRProvider <|-- MockOCRProvider

    class IReceiptExtractor {
        <<abstract>>
        +extract_data(ocr_text: str) ReceiptExtractionDraft*
    }
    class RuleBasedReceiptExtractor {
        +extract_data(ocr_text: str) ReceiptExtractionDraft
    }
    class MockReceiptExtractor {
        +extract_data(ocr_text: str) ReceiptExtractionDraft
    }
    IReceiptExtractor <|-- RuleBasedReceiptExtractor
    IReceiptExtractor <|-- MockReceiptExtractor

    class IAIEvaluator {
        <<abstract>>
        +evaluate(extracted: dict, reference: dict) GradingSummary*
    }
    class MockAIEvaluator {
        +evaluate(extracted: dict, reference: dict) GradingSummary
    }
    class StrictCompletenessEvaluator {
        +evaluate(extracted: dict, reference: dict) GradingSummary
    }
    IAIEvaluator <|-- MockAIEvaluator
    IAIEvaluator <|-- StrictCompletenessEvaluator

    %% Repositories (Materi 2, 4, 5)
    class ITransactionRepository {
        <<abstract>>
        +create(transaction) Transaction*
        +get_by_id(tx_id: int) Transaction*
        +list_by_user(user_id: int, filters) list*
        +update(transaction) Transaction*
        +delete(tx_id: int) void*
    }
    class SQLAlchemyTransactionRepository {
        -Session _db
        +create(transaction) Transaction
        +get_by_id(tx_id: int) Transaction
        +list_by_user(user_id: int, filters) list
        +update(transaction) Transaction
        +delete(tx_id: int) void
    }
    ITransactionRepository <|-- SQLAlchemyTransactionRepository

    %% Services (Business Logic Layer)
    class RetryExecutor {
        -int max_retries
        -float base_delay
        +run(service_name: str, fn, fallback_fn) tuple
    }

    class ReceiptProcessingService {
        -IOCRProvider _ocr
        -IReceiptExtractor _extractor
        -IAIEvaluator _evaluator
        -RetryExecutor _retry
        +process_receipt(image_path: str) dict
    }

    class TransactionService {
        -ITransactionRepository _repo
        +create_transaction(user_id: int, data) Transaction
        +calculate_totals(items) Decimal
    }

    ReceiptProcessingService --> IOCRProvider : depends on
    ReceiptProcessingService --> IReceiptExtractor : depends on
    ReceiptProcessingService --> IAIEvaluator : depends on
    ReceiptProcessingService --> RetryExecutor : uses
    TransactionService --> ITransactionRepository : depends on
```

---

## 2. Pemetaan 5 Prinsip SOLID (Materi 2)

| Prinsip | Penerapan Nyata di StrukIn | Penjelasan untuk Oral Code Defense |
| :--- | :--- | :--- |
| **S — Single Responsibility Principle (SRP)** | `MemoryLogTracker` hanya melacak log di memori; `ReceiptProcessingService` hanya mengorkestrasi scan struk; `TransactionService` hanya mengelola logika transaksi; `ReportService` hanya menghitung laporan. | Setiap kelas punya satu alasan berubah. Mengubah cara hitung laporan tidak menyentuh kode OCR. |
| **O — Open/Closed Principle (OCP)** | `IOCRProvider`, `IReceiptExtractor`, dan `IAIEvaluator` terbuka untuk ekstensi (misal menambah `StrictCompletenessEvaluator` atau `VisionAPIExtractor` baru) tanpa mengubah `ReceiptProcessingService`. | Kita menambah implementasi baru dengan mewarisi interface `abc.ABC`, tanpa mengedit `if/else` di service utama. |
| **L — Liskov Substitution Principle (LSP)** | `TesseractOCRProvider` dan `MockOCRProvider` sama-sama menerima `image_path: str` dan mengembalikan `str` sesuai kontrak `IOCRProvider`. Begitu pula `MockAIEvaluator` dan `StrictCompletenessEvaluator` sama-sama mengembalikan `GradingSummary`. | Subclass dapat menggantikan parent interface di runtime/testing tanpa merusak pemanggilnya. |
| **I — Interface Segregation Principle (ISP)** | Interface dipisah spesifik: `IOCRProvider` (baca teks), `IReceiptExtractor` (parsing terstruktur), `IAIEvaluator` (penilaian), `ITransactionRepository` (CRUD transaksi), `ILogTracker` (audit log). | Tidak ada satu "fat interface" yang memaksa implementasi OCR harus punya method database atau evaluasi. |
| **D — Dependency Inversion Principle (DIP)** | `ReceiptProcessingService` dan `TransactionService` bergantung pada abstraksi (`IOCRProvider`, `IAIEvaluator`, `ITransactionRepository`) yang disuntikkan via `__init__` (*constructor injection*), tanpa `isinstance()`. | High-level business logic tidak terikat langsung ke library konkret (Tesseract/SQLAlchemy), sehingga mudah di-mock saat Pytest. |
