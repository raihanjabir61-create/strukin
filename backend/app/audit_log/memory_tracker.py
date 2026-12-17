"""Implementasi MemoryLogTracker menggunakan Counter, defaultdict(list), dan set (Materi 1)."""

from collections import Counter, defaultdict

from app.business_logic.interfaces.log_tracker import ILogTracker, LogEntry


class MemoryLogTracker(ILogTracker):
    """Pelacak log aktivitas aplikasi di memori menggunakan struktur data Python standar."""

    def __init__(self) -> None:
        self._history: list[LogEntry] = []
        self._status_counts: Counter[int] = Counter()
        self._endpoints_by_status: defaultdict[int, list[str]] = defaultdict(list)
        self._unique_ips: set[str] = set()

    def record_log(self, entry: LogEntry) -> None:
        """Mencatat LogEntry immutable ke riwayat, Counter, defaultdict, dan set."""
        if not isinstance(entry.status_code, int):
            raise TypeError("status_code harus bertipe integer.")
        self._history.append(entry)
        self._status_counts[entry.status_code] += 1
        self._endpoints_by_status[entry.status_code].append(entry.endpoint)
        self._unique_ips.add(entry.ip_address)

    def get_frequency_by_status(self) -> dict[int, int]:
        """Mengembalikan frekuensi kemunculan tiap HTTP status code."""
        return dict(self._status_counts)

    def get_endpoints_by_status(self) -> dict[int, list[str]]:
        """Mengembalikan daftar endpoint yang dikelompokkan berdasarkan status code."""
        return {status: list(endpoints) for status, endpoints in self._endpoints_by_status.items()}

    def get_unique_ips(self) -> set[str]:
        """Mengembalikan himpunan IP address unik yang pernah mengakses aplikasi."""
        return set(self._unique_ips)

    def get_total_requests(self) -> int:
        """Mengembalikan total keseluruhan request yang tercatat."""
        return len(self._history)

    def get_history(self) -> list[dict]:
        """Mengembalikan riwayat LogEntry dalam format dictionary."""
        return [entry._asdict() for entry in self._history]

    def get_summary(self) -> dict:
        """Mengembalikan ringkasan lengkap statistik audit log di memori."""
        return {
            "total_requests": self.get_total_requests(),
            "frequency_by_status": self.get_frequency_by_status(),
            "endpoints_by_status": self.get_endpoints_by_status(),
            "unique_ips": sorted(self._unique_ips),
            "unique_ip_count": len(self._unique_ips),
            "history": self.get_history(),
        }
