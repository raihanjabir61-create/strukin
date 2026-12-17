"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api } from "@/services/api";

export default function UploadReceiptPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) {
      setError("Pilih foto struk (.jpg, .jpeg, .png) terlebih dahulu.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await api.uploadReceipt(file);
      router.push(`/receipts/${res.receipt_id}/review`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal mengunggah struk.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-xl rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <h1 className="text-xl font-bold text-slate-900">Upload & Scan Foto Struk</h1>
      <p className="mt-1 text-sm text-slate-500">
        Sistem akan membaca teks struk dengan OCR, mengekstraksi item, dan mengevaluasi hasil
        sebelum Anda periksa.
      </p>

      {error && (
        <div className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700" role="alert">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        <div className="rounded-lg border-2 border-dashed border-slate-300 p-6 text-center">
          <input
            type="file"
            accept=".jpg,.jpeg,.png,image/jpeg,image/png"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="mx-auto block text-sm text-slate-600"
          />
          {file && (
            <p className="mt-2 text-xs text-emerald-700">
              File dipilih: {file.name} ({Math.round(file.size / 1024)} KB)
            </p>
          )}
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-md bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
        >
          {loading ? "Memproses OCR & AI..." : "Upload & Ekstraksi Struk"}
        </button>
      </form>
    </div>
  );
}
