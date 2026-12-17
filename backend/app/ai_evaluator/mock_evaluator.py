"""Implementasi MockAIEvaluator untuk evaluasi simulasi hasil ekstraksi (Materi 7)."""

from app.business_logic.interfaces.ai_evaluator import GradingSummary, IAIEvaluator


class MockAIEvaluator(IAIEvaluator):
    """Evaluator simulasi yang menilai kelengkapan field hasil ekstraksi struk.

    Catatan: Skor ini adalah skor evaluasi simulasi untuk demonstrasi akademik,
    bukan jaminan kebenaran transaksi.
    """

    def evaluate(self, extracted_data: dict, reference_data: dict | None = None) -> GradingSummary:
        score = 0.0
        missing_parts: list[str] = []

        if extracted_data.get("store_name"):
            score += 0.30
        else:
            missing_parts.append("nama toko")

        if extracted_data.get("transaction_date"):
            score += 0.25
        else:
            missing_parts.append("tanggal transaksi")

        items = extracted_data.get("items") or []
        if len(items) > 0:
            score += 0.30
        else:
            missing_parts.append("daftar item")

        total_amount = extracted_data.get("total_amount")
        if total_amount is not None and float(total_amount) > 0:
            score += 0.15
        else:
            missing_parts.append("total transaksi")

        score = round(min(max(score, 0.0), 1.0), 2)

        if score >= 0.85:
            grade = "A"
        elif score >= 0.65:
            grade = "B"
        elif score >= 0.40:
            grade = "C"
        else:
            grade = "D"

        if not missing_parts:
            notes = "Evaluasi simulasi: seluruh field utama struk terdeteksi lengkap."
        else:
            notes = (
                "Evaluasi simulasi: perlu pemeriksaan pengguna pada bagian "
                + ", ".join(missing_parts)
                + "."
            )

        return GradingSummary(grade=grade, similarity_score=score, notes=notes)
