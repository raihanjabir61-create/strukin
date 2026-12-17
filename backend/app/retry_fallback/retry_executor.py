"""Mekanisme Retry (Exponential Backoff) & Fallback dengan Structured JSON Log (Materi 8)."""

import json
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

from app.business_logic.exceptions import TransientServiceError
from app.config import settings

T = TypeVar("T")


class RetryExecutor:
    """Menjalankan fungsi layanan dengan exponential backoff maksimal 3 kali retry."""

    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 0.5,
        sleep_fn: Callable[[float], None] = time.sleep,
        log_file: Path | None = None,
    ) -> None:
        if max_retries > 3:
            raise ValueError("Maksimal retry adalah 3 sesuai ketentuan sistem.")
        self.max_retries = max_retries
        self.base_delay = base_delay
        self._sleep = sleep_fn
        self._log_file = log_file or (settings.LOG_DIR / "retry_fallback.jsonl")

    def _write_json_log(
        self,
        service_name: str,
        attempt_number: int,
        attempt_status: str,
        error_information: str | None,
        fallback_activated: bool,
    ) -> dict:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service_name": service_name,
            "attempt_number": attempt_number,
            "attempt_status": attempt_status,
            "error_information": error_information,
            "fallback_activated": fallback_activated,
        }
        self._log_file.parent.mkdir(parents=True, exist_ok=True)
        with self._log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def run(
        self,
        service_name: str,
        operation: Callable[[], T],
        fallback_fn: Callable[[], T],
    ) -> tuple[T, bool, list[dict]]:
        """Menjalankan operation dengan retry jika terjadi TransientServiceError.

        Mengembalikan tuple: (hasil, fallback_activated, list_log_entries).
        Error permanen selain TransientServiceError langsung diteruskan tanpa retry.
        """
        logs: list[dict] = []
        total_attempts = 1 + self.max_retries

        for attempt in range(1, total_attempts + 1):
            try:
                result = operation()
                logs.append(
                    self._write_json_log(
                        service_name=service_name,
                        attempt_number=attempt,
                        attempt_status="success",
                        error_information=None,
                        fallback_activated=False,
                    )
                )
                return result, False, logs
            except TransientServiceError as exc:
                logs.append(
                    self._write_json_log(
                        service_name=service_name,
                        attempt_number=attempt,
                        attempt_status="failed",
                        error_information=str(exc),
                        fallback_activated=False,
                    )
                )
                if attempt <= self.max_retries:
                    delay = self.base_delay * (2 ** (attempt - 1))
                    self._sleep(delay)

        # Seluruh retry habis -> aktifkan fallback
        fallback_result = fallback_fn()
        logs.append(
            self._write_json_log(
                service_name=service_name,
                attempt_number=total_attempts,
                attempt_status="fallback_success",
                error_information="Seluruh percobaan retry gagal; fallback diaktifkan.",
                fallback_activated=True,
            )
        )
        return fallback_result, True, logs
