"""Pengujian Materi 7: AI Evaluator (GradingSummary, MockAIEvaluator & substitusi)."""

import pytest
from pydantic import ValidationError

from app.ai_evaluator.mock_evaluator import MockAIEvaluator
from app.ai_evaluator.strict_evaluator import StrictCompletenessEvaluator
from app.business_logic.interfaces.ai_evaluator import GradingSummary, IAIEvaluator


def test_mock_ai_evaluator_complete_data() -> None:
    evaluator: IAIEvaluator = MockAIEvaluator()
    summary = evaluator.evaluate(
        {
            "store_name": "Minimarket A",
            "transaction_date": "2026-12-14",
            "items": [{"item_name": "Roti", "quantity": 1, "unit_price": 12000, "subtotal": 12000}],
            "total_amount": 12000,
        }
    )
    assert isinstance(summary, GradingSummary)
    assert summary.grade == "A"
    assert summary.similarity_score == 1.0


def test_grading_summary_rejects_invalid_output() -> None:
    with pytest.raises(ValidationError):
        GradingSummary(grade="Z", similarity_score=0.5, notes="Invalid grade")  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        GradingSummary(grade="A", similarity_score=1.5, notes="Score out of range")


def test_swap_evaluator_implementation() -> None:
    evaluators: list[IAIEvaluator] = [MockAIEvaluator(), StrictCompletenessEvaluator()]
    sample = {
        "store_name": "Toko B",
        "transaction_date": "2026-12-14",
        "items": [{"item_name": "Teh", "quantity": 1, "unit_price": 5000, "subtotal": 5000}],
        "total_amount": 99999,  # Tidak cocok dengan subtotal
    }
    res_mock = evaluators[0].evaluate(sample)
    res_strict = evaluators[1].evaluate(sample)
    assert res_mock.grade == "A"
    assert res_strict.grade == "B"
