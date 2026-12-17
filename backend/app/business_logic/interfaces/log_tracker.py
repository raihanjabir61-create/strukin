"""Interface ILogTracker dan struktur data immutable LogEntry (Materi 1 & 2)."""

from abc import ABC, abstractmethod
from collections import namedtuple

# Struktur data immutable untuk mencatat setiap entry log request
LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])


class ILogTracker(ABC):
    """Abstraksi tracker audit log di memori."""

    @abstractmethod
    def record_log(self, entry: LogEntry) -> None:
        """Mencatat satu LogEntry ke dalam tracker."""

    @abstractmethod
    def get_frequency_by_status(self) -> dict[int, int]:
        """Mengembalikan jumlah frekuensi request berdasarkan HTTP status code."""
