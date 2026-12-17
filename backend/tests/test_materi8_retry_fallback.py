"""Pengujian Materi 8: Retry (Exponential Backoff), Fallback & Structured JSON Log."""

import json
from pathlib import Path
import pytest

from app.business_logic.exceptions import InvalidReceiptFileError, TransientServiceError
from app.retry_fallback.retry_executor import RetryExecutor


def test_retry_succeeds_first_attempt(tmp_path: Path) -> None:
    delays: list[float] = []
    log_file = tmp_path / "rf1.jsonl"
    executor = RetryExecutor(max_retries=3, base_delay=0.5, sleep_fn=delays.append, log_file=log_file)

    result, fallback_used, logs = executor.run(
        service_name="ocr:mock",
        operation=lambda: "OK",
        fallback_fn=lambda: "FALLBACK",
    )
    assert result == "OK"
    assert fallback_used is False
    assert delays == []
    assert len(logs) == 1
    assert logs[0]["attempt_status"] == "success"


def test_retry_transient_failure_then_succeeds_with_exponential_backoff(tmp_path: Path) -> None:
    delays: list[float] = []
    attempts = {"count": 0}
    log_file = tmp_path / "rf2.jsonl"
    executor = RetryExecutor(max_retries=3, base_delay=0.5, sleep_fn=delays.append, log_file=log_file)

    def flaky_op() -> str:
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise TransientServiceError("Timeout sementara")
        return "BERHASIL_KE_3"

    result, fallback_used, logs = executor.run(
        service_name="ocr:tesseract",
        operation=flaky_op,
        fallback_fn=lambda: "FALLBACK",
    )
    assert result == "BERHASIL_KE_3"
    assert fallback_used is False
    assert delays == [0.5, 1.0]
    assert len(logs) == 3


def test_retry_exhausted_activates_fallback_and_writes_json_log(tmp_path: Path) -> None:
    delays: list[float] = []
    log_file = tmp_path / "rf3.jsonl"
    executor = RetryExecutor(max_retries=3, base_delay=0.5, sleep_fn=delays.append, log_file=log_file)

    def always_fail() -> str:
        raise TransientServiceError("Layanan mati")

    result, fallback_used, logs = executor.run(
        service_name="extractor:rule",
        operation=always_fail,
        fallback_fn=lambda: "DATA_FALLBACK",
    )
    assert result == "DATA_FALLBACK"
    assert fallback_used is True
    assert delays == [0.5, 1.0, 2.0]
    assert len(logs) == 5  # 4 failed attempts + 1 fallback_success

    lines = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines()]
    assert lines[-1]["fallback_activated"] is True
    assert all(
        {"timestamp", "service_name", "attempt_number", "attempt_status", "error_information", "fallback_activated"}
        <= set(entry.keys())
        for entry in lines
    )


def test_permanent_error_is_not_retried(tmp_path: Path) -> None:
    delays: list[float] = []
    executor = RetryExecutor(max_retries=3, base_delay=0.5, sleep_fn=delays.append, log_file=tmp_path / "rf4.jsonl")

    def invalid_input() -> str:
        raise InvalidReceiptFileError("File corrupt")

    with pytest.raises(InvalidReceiptFileError):
        executor.run(
            service_name="ocr:mock",
            operation=invalid_input,
            fallback_fn=lambda: "FALLBACK",
        )
    assert delays == []
