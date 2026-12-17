"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, formatRupiah } from "@/services/api";
import type { Category, ReceiptUploadResponse } from "@/types";

interface EditableItem {
  item_name: string;
  quantity: number;
  unit_price: number;
}

export default function ReviewReceiptPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [data, setData] = useState<ReceiptUploadResponse | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [storeName, setStoreName] = useState("");
  const [txDate, setTxDate] = useState("");
  const [categoryId, setCategoryId] = useState<number>(1);
  const [notes, setNotes] = useState("");
  const [items, setItems] = useState<EditableItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [res, cats] = await Promise.all([
          api.getReceiptResult(params.id),
          api.getCategories(),
        ]);
        setData(res);
        setCategories(cats);
        if (cats.length > 0) setCategoryId(cats[0].id);

        if (res.extracted_data) {
          setStoreName(res.extracted_data.store_name || "");
          setTxDate(res.extracted_data.transaction_date || new Date().toISOString().slice(0, 10));
          setItems(
            res.extracted_data.items.map((item) => ({
              item_name: item.item_name,
              quantity: Number(item.quantity),
              unit_price: Number(item.unit_price),
            }))
          );
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Gagal memuat hasil ekstraksi.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [params.id]);

  function updateItem(idx: number, field: keyof EditableItem, value: string | number) {
    setItems((prev) =>
      prev.map((item, i) => (i === idx ? { ...item, [field]: value } : item))
    );
  }

  function addItem() {
    setItems((prev) => [...prev, { item_name: "", quantity: 1, unit_price: 0 }]);
  }

  function removeItem(idx: number) {
    setItems((prev) => prev.filter((_, i) => i !== idx));
  }

  const computedTotal = items.reduce(
    (sum, item) => sum + Number(item.quantity || 0) * Number(item.unit_price || 0),
    0
  );

  async function handleConfirm(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      const tx = await api.confirmReceipt(params.id, {
        category_id: categoryId,
        store_name: storeName,
        transaction_date: txDate,
        notes,
        items,
      });
      router.push(`/transactions/${tx.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan transaksi.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Memuat hasil ekstraksi...</p>;
  if (error && !data) return <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">{error}</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Review & Koreksi Hasil Struk</h1>
          <p className="text-sm text-slate-500">
            Periksa dan perbaiki data hasil OCR/AI sebelum disimpan ke database.
          </p>
        </div>
        {data && (
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="rounded-full bg-slate-100 px-3 py-1 font-medium text-slate-700">
              Sumber: {data.source_type}
            </span>
            {data.fallback_activated && (
              <span className="rounded-full bg-amber-100 px-3 py-1 font-semibold text-amber-800">
                Fallback Aktif
              </span>
            )}
            {data.evaluation && (
              <span className="rounded-full bg-emerald-100 px-3 py-1 font-semibold text-emerald-800">
                AI Evaluator (Simulasi): Grade {data.evaluation.grade} (
                {Math.round(data.evaluation.similarity_score * 100)}%)
              </span>
            )}
          </div>
        )}
      </div>

      {data?.evaluation && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-900">
          <strong>Catatan Evaluator:</strong> {data.evaluation.notes}
        </div>
      )}

      {error && <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <h2 className="text-sm font-semibold text-slate-900">Teks Mentah OCR</h2>
          <pre className="mt-3 whitespace-pre-wrap rounded-md bg-slate-50 p-3 text-xs text-slate-700">
            {data?.ocr_text || "Tidak ada teks OCR."}
          </pre>
        </div>

        <form
          onSubmit={handleConfirm}
          className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 lg:col-span-2"
        >
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-slate-700">Nama Toko</label>
              <input
                type="text"
                required
                value={storeName}
                onChange={(e) => setStoreName(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">Tanggal Transaksi</label>
              <input
                type="date"
                required
                value={txDate}
                onChange={(e) => setTxDate(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">Kategori</label>
              <select
                value={categoryId}
                onChange={(e) => setCategoryId(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">Catatan (Opsional)</label>
              <input
                type="text"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-900">Daftar Barang</h3>
              <button
                type="button"
                onClick={addItem}
                className="rounded border border-slate-300 px-2.5 py-1 text-xs font-medium hover:bg-slate-50"
              >
                + Tambah Item
              </button>
            </div>

            {items.map((item, idx) => (
              <div key={idx} className="grid grid-cols-12 gap-2">
                <input
                  type="text"
                  required
                  placeholder="Nama barang"
                  value={item.item_name}
                  onChange={(e) => updateItem(idx, "item_name", e.target.value)}
                  className="col-span-5 rounded-md border border-slate-300 px-2.5 py-1.5 text-sm"
                />
                <input
                  type="number"
                  min={0.01}
                  step="any"
                  required
                  value={item.quantity}
                  onChange={(e) => updateItem(idx, "quantity", Number(e.target.value))}
                  className="col-span-2 rounded-md border border-slate-300 px-2.5 py-1.5 text-sm"
                />
                <input
                  type="number"
                  min={0}
                  step="any"
                  required
                  value={item.unit_price}
                  onChange={(e) => updateItem(idx, "unit_price", Number(e.target.value))}
                  className="col-span-4 rounded-md border border-slate-300 px-2.5 py-1.5 text-sm"
                />
                <button
                  type="button"
                  onClick={() => removeItem(idx)}
                  disabled={items.length <= 1}
                  className="col-span-1 rounded-md border border-red-200 text-xs text-red-600 hover:bg-red-50 disabled:opacity-40"
                >
                  X
                </button>
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between border-t border-slate-200 pt-4">
            <span className="text-sm font-medium text-slate-600">
              Estimasi Total: <strong className="text-slate-900">{formatRupiah(computedTotal)}</strong>
            </span>
            <button
              type="submit"
              disabled={saving}
              className="rounded-md bg-emerald-600 px-5 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              {saving ? "Menyimpan..." : "Konfirmasi & Simpan Transaksi"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
