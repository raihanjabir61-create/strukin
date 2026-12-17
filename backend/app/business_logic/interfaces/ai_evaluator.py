"""Interface abstraksi IAIEvaluator dan model Pydantic GradingSummary (Materi 2 & 7)."""

from abc import ABC, abstractmethod
from typing import Literal
from pydantic import BaseModel, Field


class GradingSummary(BaseModel):
    """Model Pydantic hasil evaluasi kelengkapan/kemiripan ekstraksi (Materi 7)."""

    grade: Literal["A", "B", "C", "D"] = Field(
        ..., description="Nilai evaluasi simulasi kelengkapan hasil ekstraksi"
    )
    similarity_score: float = Field(
        ..., ge=0.0, le=1.0, description="Skor kemiripan/kelengkapan simulasi (0.0 - 1.0)"
    )
    notes: str = Field(..., min_length=1, description="Catatan hasil evaluasi simulasi")


class IAIEvaluator(ABC):
    """Kontrak abstrak untuk mengevaluasi kualitas hasil ekstraksi struk."""

    @abstractmethod
    def evaluate(self, extracted_data: dict, reference_data: dict | None = None) -> GradingSummary:
        """Mengevaluasi hasil ekstraksi dan mengembalikan GradingSummary tervalidasi."""
