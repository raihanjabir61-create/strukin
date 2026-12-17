"""Custom domain exceptions untuk Layered Architecture (Materi 4).

Memisahkan error domain bisnis dari detail HTTP agar Business Logic Layer
tetap independen dari framework FastAPI.
"""


class StrukInDomainError(Exception):
    """Base exception untuk seluruh error domain bisnis StrukIn."""

    def __init__(self, message: str, error_code: str = "DOMAIN_ERROR", status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code


class AuthenticationError(StrukInDomainError):
    """Kredensial tidak valid atau token autentikasi gagal."""

    def __init__(self, message: str = "Email atau password tidak valid."):
        super().__init__(message=message, error_code="AUTHENTICATION_FAILED", status_code=401)


class AuthorizationError(StrukInDomainError):
    """Pengguna tidak memiliki hak akses atas resource milik pengguna lain."""

    def __init__(self, message: str = "Anda tidak memiliki akses ke data ini."):
        super().__init__(message=message, error_code="FORBIDDEN_ACCESS", status_code=403)


class DuplicateResourceError(StrukInDomainError):
    """Resource unik (misal email) sudah terdaftar."""

    def __init__(self, message: str = "Data sudah terdaftar."):
        super().__init__(message=message, error_code="DUPLICATE_RESOURCE", status_code=409)


class ReceiptNotFoundError(StrukInDomainError):
    """Data struk tidak ditemukan."""

    def __init__(self, message: str = "Struk tidak ditemukan."):
        super().__init__(message=message, error_code="RECEIPT_NOT_FOUND", status_code=404)


class InvalidReceiptFileError(StrukInDomainError):
    """File struk yang diunggah tidak memenuhi validasi format/ukuran."""

    def __init__(self, message: str = "File struk tidak valid."):
        super().__init__(message=message, error_code="INVALID_RECEIPT_FILE", status_code=400)


class ExtractionFailedError(StrukInDomainError):
    """Proses OCR atau ekstraksi gagal dijalankan."""

    def __init__(self, message: str = "Gagal mengekstraksi informasi struk."):
        super().__init__(message=message, error_code="EXTRACTION_FAILED", status_code=502)


class TransactionNotFoundError(StrukInDomainError):
    """Data transaksi tidak ditemukan."""

    def __init__(self, message: str = "Transaksi tidak ditemukan."):
        super().__init__(message=message, error_code="TRANSACTION_NOT_FOUND", status_code=404)


class TransactionValidationError(StrukInDomainError):
    """Pelanggaran aturan bisnis transaksi (misal nilai negatif atau item kosong)."""

    def __init__(self, message: str = "Data transaksi tidak memenuhi aturan bisnis."):
        super().__init__(message=message, error_code="TRANSACTION_VALIDATION_ERROR", status_code=422)


class CategoryNotFoundError(StrukInDomainError):
    """Kategori tidak ditemukan."""

    def __init__(self, message: str = "Kategori tidak ditemukan."):
        super().__init__(message=message, error_code="CATEGORY_NOT_FOUND", status_code=404)


class CategoryInUseError(StrukInDomainError):
    """Kategori tidak dapat dihapus karena masih digunakan transaksi."""

    def __init__(self, message: str = "Kategori masih digunakan oleh transaksi."):
        super().__init__(message=message, error_code="CATEGORY_IN_USE", status_code=409)


class TransientServiceError(Exception):
    """Error sementara pada layanan OCR/AI yang layak dicoba ulang (retry)."""
