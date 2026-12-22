"""Service orkestrasi upload struk, OCR, AI Extractor, Evaluator, Retry/Fallback & Konfirmasi."""

import uuid
from datetime import date
from pathlib import Path

from app.business_logic.exceptions import (
    AuthorizationError,
    InvalidReceiptFileError,
    ReceiptNotFoundError,
    TransactionValidationError,
)
from app.business_logic.interfaces.ai_evaluator import IAIEvaluator
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.business_logic.interfaces.receipt_extractor import IReceiptExtractor
from app.business_logic.interfaces.repositories import IReceiptRepository
from app.business_logic.services.transaction_service import TransactionService
from app.config import settings
from app.models.entities import Receipt, Transaction
from app.receipt_processing.mock_ocr import MockOCRProvider
from app.receipt_processing.rule_extractor import MockReceiptExtractor
from app.receipt_processing.smart_ocr import SmartLocalOCRProvider
from app.retry_fallback.retry_executor import RetryExecutor
from app.schemas.receipt import (
    ExtractedReceiptPayload,
    ReceiptConfirmRequest,
    ReceiptUploadResponse,
)
from app.schemas.transaction import TransactionCreate, TransactionItemInput


class ReceiptProcessingService:
    ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
    ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png"}

    def __init__(
        self,
        receipt_repo: IReceiptRepository,
        ocr_provider: IOCRProvider,
        extractor: IReceiptExtractor,
        evaluator: IAIEvaluator,
        retry_executor: RetryExecutor,
        transaction_service: TransactionService,
    ) -> None:
        self._receipts = receipt_repo
        self._ocr = ocr_provider
        self._extractor = extractor
        self._evaluator = evaluator
        self._retry = retry_executor
        self._tx_service = transaction_service

    def validate_and_save_file(self, filename: str | None, content_type: str | None, content: bytes) -> str:
        if not filename:
            raise InvalidReceiptFileError("Nama file tidak boleh kosong.")
        ext = Path(filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise InvalidReceiptFileError("Format file harus .jpg, .jpeg, atau .png.")
        if content_type and content_type.lower() not in self.ALLOWED_MIME_TYPES:
            raise InvalidReceiptFileError("MIME type file tidak didukung.")
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(content) == 0 or len(content) > max_bytes:
            raise InvalidReceiptFileError(
                f"Ukuran file harus antara 1 byte hingga {settings.MAX_UPLOAD_SIZE_MB} MB."
            )

        settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}{ext}"
        target_path = settings.UPLOAD_DIR / safe_name
        target_path.write_bytes(content)
        return str(target_path)

    def process_upload(
        self,
        user_id: int,
        filename: str | None,
        content_type: str | None,
        content: bytes,
    ) -> ReceiptUploadResponse:
        # 1. Validasi file permanen (TIDAK di-retry jika gagal)
        saved_path = self.validate_and_save_file(filename, content_type, content)

        receipt = self._receipts.create(
            user_id=user_id,
            image_path=saved_path,
            processing_status="uploaded",
            source_type=self._ocr.provider_name,
        )

        # 2. OCR dengan Retry & Smart Fallback (prioritas SmartLocalOCR sebelum MockOCR)
        self._receipts.update(receipt, processing_status="ocr_processing")
        fallback_ocr: IOCRProvider = (
            SmartLocalOCRProvider()
            if self._ocr.provider_name == "gemini_vision"
            else MockOCRProvider()
        )
        ocr_text, ocr_fallback, _ = self._retry.run(
            service_name=f"ocr:{self._ocr.provider_name}",
            operation=lambda: self._ocr.extract_text(saved_path),
            fallback_fn=lambda: self._safe_fallback_ocr(fallback_ocr, saved_path),
        )

        # 3. AI Extractor dengan Retry & Fallback
        self._receipts.update(receipt, ocr_text=ocr_text, processing_status="ai_extracting")
        fallback_extractor = MockReceiptExtractor()
        raw_extracted, ext_fallback, _ = self._retry.run(
            service_name=f"extractor:{self._extractor.extractor_name}",
            operation=lambda: self._extractor.extract_data(ocr_text),
            fallback_fn=lambda: fallback_extractor.extract_data(ocr_text),
        )

        fallback_activated = ocr_fallback or ext_fallback
        source_type = "fallback" if fallback_activated else self._ocr.provider_name
        status = "fallback_used" if fallback_activated else "waiting_for_review"

        extracted_payload = ExtractedReceiptPayload(**raw_extracted)

        # 4. AI Evaluator (Materi 7)
        self._receipts.update(receipt, processing_status="evaluating")
        evaluation = self._evaluator.evaluate(extracted_payload.model_dump(mode="json"))

        parsed_date: date | None = extracted_payload.transaction_date
        self._receipts.update(
            receipt,
            store_name=extracted_payload.store_name,
            receipt_date=parsed_date,
            processing_status=status,
            source_type=source_type,
            extracted_payload=extracted_payload.model_dump(mode="json"),
            evaluation_summary=evaluation.model_dump(mode="json"),
        )

        return ReceiptUploadResponse(
            receipt_id=receipt.id,
            processing_status=status,
            source_type=source_type,
            fallback_activated=fallback_activated,
            ocr_text=ocr_text,
            extracted_data=extracted_payload,
            evaluation=evaluation,
        )

    @staticmethod
    def _safe_fallback_ocr(primary_fallback: IOCRProvider, image_path: str) -> str:
        try:
            return primary_fallback.extract_text(image_path)
        except Exception:
            return MockOCRProvider().extract_text(image_path)

    def list_receipts(self, user_id: int) -> list[Receipt]:
        return self._receipts.list_by_user(user_id)

    def get_receipt(self, user_id: int, receipt_id: int) -> Receipt:
        receipt = self._receipts.get_by_id(receipt_id)
        if not receipt:
            raise ReceiptNotFoundError()
        if receipt.user_id != user_id:
            raise AuthorizationError("Anda tidak memiliki akses ke struk ini.")
        return receipt

    def get_receipt_result(self, user_id: int, receipt_id: int) -> ReceiptUploadResponse:
        receipt = self.get_receipt(user_id, receipt_id)
        extracted = (
            ExtractedReceiptPayload(**receipt.extracted_payload)
            if receipt.extracted_payload
            else None
        )
        from app.business_logic.interfaces.ai_evaluator import GradingSummary

        evaluation = (
            GradingSummary(**receipt.evaluation_summary)
            if receipt.evaluation_summary
            else None
        )
        return ReceiptUploadResponse(
            receipt_id=receipt.id,
            processing_status=receipt.processing_status,
            source_type=receipt.source_type,
            fallback_activated=receipt.source_type == "fallback",
            ocr_text=receipt.ocr_text,
            extracted_data=extracted,
            evaluation=evaluation,
        )

    def confirm_receipt(
        self, user_id: int, receipt_id: int, payload: ReceiptConfirmRequest
    ) -> Transaction:
        receipt = self.get_receipt(user_id, receipt_id)
        if receipt.processing_status == "saved":
            raise TransactionValidationError("Struk ini sudah dikonfirmasi menjadi transaksi.")

        tx_create = TransactionCreate(
            category_id=payload.category_id,
            transaction_date=payload.transaction_date,
            store_name=payload.store_name,
            notes=payload.notes,
            discount_amount=payload.discount_amount,
            tax_amount=payload.tax_amount,
            service_charge=payload.service_charge,
            other_charges=payload.other_charges,
            rounding_amount=payload.rounding_amount,
            tax_included=payload.tax_included,
            items=[
                TransactionItemInput(
                    item_name=i.item_name,
                    quantity=i.quantity,
                    unit_price=i.unit_price,
                )
                for i in payload.items
            ],
        )
        tx = self._tx_service.create_transaction(
            user_id=user_id, payload=tx_create, receipt_id=receipt.id
        )
        self._receipts.update(receipt, processing_status="saved")
        return tx

    def delete_receipt(self, user_id: int, receipt_id: int) -> None:
        receipt = self.get_receipt(user_id, receipt_id)
        self._receipts.delete(receipt)
