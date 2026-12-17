"""Pengujian Materi 2: Lima Prinsip SOLID (SRP, OCP, LSP, ISP, DIP)."""

from pathlib import Path
from sqlalchemy.orm import Session

from app.ai_evaluator.mock_evaluator import MockAIEvaluator
from app.ai_evaluator.strict_evaluator import StrictCompletenessEvaluator
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.business_logic.services.receipt_service import ReceiptProcessingService
from app.business_logic.services.transaction_service import TransactionService
from app.data_access.repositories.category_repository import SQLAlchemyCategoryRepository
from app.data_access.repositories.receipt_repository import SQLAlchemyReceiptRepository
from app.data_access.repositories.transaction_repository import SQLAlchemyTransactionRepository
from app.data_access.repositories.user_repository import SQLAlchemyUserRepository
from app.receipt_processing.mock_ocr import MockOCRProvider
from app.receipt_processing.rule_extractor import MockReceiptExtractor, RuleBasedReceiptExtractor
from app.retry_fallback.retry_executor import RetryExecutor


class CustomStubOCRProvider(IOCRProvider):
    """Implementasi baru untuk membuktikan OCP & LSP tanpa mengubah ReceiptProcessingService."""

    @property
    def provider_name(self) -> str:
        return "custom_stub"

    def extract_text(self, image_path: str) -> str:
        return "TOKO MAJU\nTanggal: 2026-12-15\nKopi 2 x 10000 = 20000\nTOTAL 20000"


def test_solid_dependency_injection_and_ocp(db_session: Session, tmp_path: Path) -> None:
    user = SQLAlchemyUserRepository(db_session).create("Tester", "solid@example.com", "hash")
    tx_service = TransactionService(
        transaction_repo=SQLAlchemyTransactionRepository(db_session),
        category_repo=SQLAlchemyCategoryRepository(db_session),
    )

    # Inject CustomStubOCRProvider + StrictCompletenessEvaluator (ekstensi OCP)
    service = ReceiptProcessingService(
        receipt_repo=SQLAlchemyReceiptRepository(db_session),
        ocr_provider=CustomStubOCRProvider(),
        extractor=RuleBasedReceiptExtractor(),
        evaluator=StrictCompletenessEvaluator(),
        retry_executor=RetryExecutor(max_retries=1, base_delay=0.0, log_file=tmp_path / "rf.jsonl"),
        transaction_service=tx_service,
    )

    result = service.process_upload(
        user_id=user.id,
        filename="struk.png",
        content_type="image/png",
        content=b"fake-image-bytes",
    )

    assert result.source_type == "custom_stub"
    assert result.extracted_data is not None
    assert result.extracted_data.store_name == "TOKO MAJU"
    assert result.evaluation is not None
    assert result.evaluation.grade == "A"

    # Substitusi LSP dengan MockOCRProvider + MockReceiptExtractor + MockAIEvaluator
    service_mock = ReceiptProcessingService(
        receipt_repo=SQLAlchemyReceiptRepository(db_session),
        ocr_provider=MockOCRProvider(),
        extractor=MockReceiptExtractor(),
        evaluator=MockAIEvaluator(),
        retry_executor=RetryExecutor(max_retries=1, base_delay=0.0, log_file=tmp_path / "rf2.jsonl"),
        transaction_service=tx_service,
    )
    result_mock = service_mock.process_upload(
        user_id=user.id,
        filename="struk2.jpg",
        content_type="image/jpeg",
        content=b"fake-image-bytes-2",
    )
    assert result_mock.source_type == "mock"
    assert result_mock.evaluation is not None
