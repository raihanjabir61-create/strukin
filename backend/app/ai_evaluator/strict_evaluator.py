"""Implementasi alternatif IAIEvaluator untuk membuktikan prinsip OCP & LSP (Materi 2 & 7)."""

from app.business_logic.interfaces.ai_evaluator import GradingSummary, IAIEvaluator


class StrictCompletenessEvaluator(IAIEvaluator):
    """Evaluator alternatif yang juga memeriksa konsistensi jumlah subtotal item terhadap total."""

    def evaluate(self, extracted_data: dict, reference_data: dict | None = None) -> GradingSummary:
        items = extracted_data.get("items") or []
        has_store = bool(extracted_data.get("store_name"))
        has_date = bool(extracted_data.get("transaction_date"))
        has_items = len(items) > 0

        subtotal_sum = sum(float(item.get("subtotal", 0)) for item in items)
        total_amount = float(extracted_data.get("total_amount") or 0)
        totals_match = has_items and abs(subtotal_sum - total_amount) < 0.01

        score = (
            (0.25 if has_store else 0.0)
            + (0.20 if has_date else 0.0)
            + (0.30 if has_items else 0.0)
            + (0.25 if totals_match else 0.0)
        )
        score = round(score, 2)

        if score >= 0.90:
            grade = "A"
        elif score >= 0.70:
            grade = "B"
        elif score >= 0.45:
            grade = "C"
        else:
            grade = "D"

        note_suffix = (
            "Total sesuai penjumlahan item."
            if totals_match
            else "Total belum cocok dengan penjumlahan item."
        )
        return GradingSummary(
            grade=grade,
            similarity_score=score,
            notes=f"Evaluasi ketat (simulasi): {note_suffix}",
        )
