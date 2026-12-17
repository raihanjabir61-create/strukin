"""Dependency Injection factories untuk Presentation Layer FastAPI (Materi 2 & 4)."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.ai_evaluator.mock_evaluator import MockAIEvaluator
from app.business_logic.exceptions import AuthenticationError
from app.business_logic.interfaces.ai_evaluator import IAIEvaluator
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor
from app.business_logic.services.audit_service import AuditService
from app.business_logic.services.auth_service import AuthService
from app.business_logic.services.category_service import CategoryService
from app.business_logic.services.receipt_service import ReceiptProcessingService
from app.business_logic.services.report_service import ReportService
from app.business_logic.services.transaction_service import TransactionService
from app.config import settings
from app.data_access.repositories.audit_log_repository import SQLAlchemyAuditLogRepository
from app.data_access.repositories.category_repository import SQLAlchemyCategoryRepository
from app.data_access.repositories.receipt_repository import SQLAlchemyReceiptRepository
from app.data_access.repositories.transaction_repository import SQLAlchemyTransactionRepository
from app.data_access.repositories.user_repository import SQLAlchemyUserRepository
from app.database.session import get_db
from app.models.entities import User
from app.receipt_processing.gemini_vision_ocr import GeminiVisionOCRProvider
from app.receipt_processing.mock_ocr import MockOCRProvider
from app.receipt_processing.rapid_ocr import RapidOCRProvider
from app.receipt_processing.rule_extractor import MockReceiptExtractor, RuleBasedReceiptExtractor
from app.receipt_processing.smart_ocr import SmartLocalOCRProvider
from app.receipt_processing.tesseract_ocr import TesseractOCRProvider
from app.retry_fallback.retry_executor import RetryExecutor

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(user_repo=SQLAlchemyUserRepository(db))


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    if not credentials or not credentials.credentials:
        raise AuthenticationError("Token autentikasi diperlukan.")
    user_id = auth_service.decode_access_token(credentials.credentials)
    return auth_service.get_user_by_id(user_id)


def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(audit_repo=SQLAlchemyAuditLogRepository(db))


def get_category_service(db: Session = Depends(get_db)) -> CategoryService:
    return CategoryService(category_repo=SQLAlchemyCategoryRepository(db))


def get_transaction_service(db: Session = Depends(get_db)) -> TransactionService:
    return TransactionService(
        transaction_repo=SQLAlchemyTransactionRepository(db),
        category_repo=SQLAlchemyCategoryRepository(db),
    )


def get_report_service(db: Session = Depends(get_db)) -> ReportService:
    return ReportService(transaction_repo=SQLAlchemyTransactionRepository(db))


def _build_ocr_provider() -> IOCRProvider:
    provider = settings.OCR_PROVIDER.lower()
    if provider == "auto":
        return SmartLocalOCRProvider()
    if provider == "gemini":
        return GeminiVisionOCRProvider()
    if provider == "rapidocr":
        return RapidOCRProvider()
    if provider == "tesseract":
        return TesseractOCRProvider()
    return MockOCRProvider()


def _build_extractor() -> IReceiptExtractor:
    if settings.EXTRACTOR_PROVIDER.lower() == "mock":
        return MockReceiptExtractor()
    return RuleBasedReceiptExtractor()


def _build_evaluator() -> IAIEvaluator:
    return MockAIEvaluator()


def get_receipt_service(
    db: Session = Depends(get_db),
    tx_service: TransactionService = Depends(get_transaction_service),
) -> ReceiptProcessingService:
    return ReceiptProcessingService(
        receipt_repo=SQLAlchemyReceiptRepository(db),
        ocr_provider=_build_ocr_provider(),
        extractor=_build_extractor(),
        evaluator=_build_evaluator(),
        retry_executor=RetryExecutor(max_retries=3, base_delay=0.2),
        transaction_service=tx_service,
    )


def get_client_ip(request: Request) -> str:
    return request.client.host if request.client else "127.0.0.1"
