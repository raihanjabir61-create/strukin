"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, Plus, Sparkles, Trash2 } from "lucide-react";
import { api, formatRupiah } from "@/services/api";
import type { Category, ReceiptUploadResponse } from "@/types";
import {
  BentoSurface,
  MagneticButton,
  SkeletonBlock,
  SPRING_PHYSICS,
} from "@/components/MotionPrimitives";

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

        let defaultCatId = cats.length > 0 ? cats[0].id : 1;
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

          const freq: Record<string, number> = {};
          for (const item of res.extracted_data.items) {
            if (item.suggested_category && item.suggested_category !== "Lainnya") {
              freq[item.suggested_category] = (freq[item.suggested_category] || 0) + 1;
            }
          }
          const topSuggested = Object.entries(freq).sort((a, b) => b[1] - a[1])[0]?.[0];
          const matched = cats.find(
            (c) => c.name.toLowerCase() === (topSuggested || "Lainnya").toLowerCase()
          );
          if (matched) defaultCatId = matched.id;
        }
        setCategoryId(defaultCatId);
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

  if (loading) {
    return (
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <SkeletonBlock className="h-96 lg:col-span-4" />
        <SkeletonBlock className="h-96 lg:col-span-8" />
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
        {error}
      </div>
    );
  }

  const warnings = data?.extracted_data?.warnings || [];
  const receiptTotal = data?.extracted_data?.receipt_total;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
            Review & Koreksi Hasil Struk
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 sm:text-sm">
            Periksa nama toko, tanggal, daftar barang, dan harga sebelum menyimpan transaksi.
          </p>
        </div>

        {data && (
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="rounded-full border border-slate-200 bg-white px-3 py-1 font-medium text-zinc-700">
              Sumber: {data.source_type}
            </span>
            {data.fallback_activated && (
              <span className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1 font-semibold text-amber-800">
                Fallback Aktif
              </span>
            )}
            {data.evaluation && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 font-semibold text-emerald-800">
                <Sparkles className="h-3.5 w-3.5" strokeWidth={2} />
                Evaluator (Simulasi): Grade {data.evaluation.grade} (
                {Math.round(data.evaluation.similarity_score * 100)}%)
              </span>
            )}
          </div>
        )}
      </div>

      {data?.evaluation && (
        <div className="flex items-start gap-2.5 rounded-2xl border border-emerald-200/80 bg-emerald-50/70 p-4 text-sm text-emerald-900">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" strokeWidth={2} />
          <div>
            <strong>Catatan Evaluator:</strong> {data.evaluation.notes}
          </div>
        </div>
      )}

      {warnings.length > 0 && (
        <div className="flex items-start gap-2.5 rounded-2xl border border-amber-200/80 bg-amber-50/80 p-4 text-sm text-amber-900">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" strokeWidth={2} />
          <div className="space-y-1">
            <strong>Perlu Perhatian:</strong>
            <ul className="list-disc pl-5">
              {warnings.map((w, idx) => (
                <li key={idx}>{w}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <BentoSurface className="lg:col-span-4 lg:sticky lg:top-20" delay={0.04}>
          <h2 className="text-sm font-semibold text-zinc-900">Teks Mentah OCR</h2>
          <pre className="font-mono-num mt-3 max-h-[520px] overflow-auto whitespace-pre-wrap rounded-2xl border border-slate-200/70 bg-slate-50 p-4 text-xs leading-relaxed text-zinc-700">
            {data?.ocr_text || "Tidak ada teks OCR."}
          </pre>
        </BentoSurface>

        <BentoSurface className="lg:col-span-8" delay={0.08}>
          <form onSubmit={handleConfirm} className="space-y-6">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Nama Toko
                </label>
                <input
                  type="text"
                  required
                  value={storeName}
                  onChange={(e) => setStoreName(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-emerald-500"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Tanggal Transaksi
                </label>
                <input
                  type="date"
                  required
                  value={txDate}
                  onChange={(e) => setTxDate(e.target.value)}
                  className="font-mono-num w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-emerald-500"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Kategori
                </label>
                <select
                  value={categoryId}
                  onChange={(e) => setCategoryId(Number(e.target.value))}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-emerald-500"
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Catatan (Opsional)
                </label>
                <input
                  type="text"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-emerald-500"
                />
              </div>
            </div>

            <div className="space-y-3 border-t border-slate-100 pt-5">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-zinc-900">
                  Daftar Barang ({items.length} item)
                </h3>
                <button
                  type="button"
                  onClick={addItem}
                  className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-zinc-700 transition hover:bg-slate-50 active:scale-[0.98]"
                >
                  <Plus className="h-3.5 w-3.5" strokeWidth={2} />
                  <span>Tambah Item</span>
                </button>
              </div>

              <div className="grid grid-cols-12 gap-2 px-1 text-[11px] font-semibold uppercase tracking-wider text-zinc-500">
                <span className="col-span-5">Nama Barang</span>
                <span className="col-span-2">Qty</span>
                <span className="col-span-2">Harga</span>
                <span className="col-span-2 text-right">Subtotal</span>
                <span className="col-span-1"></span>
              </div>

              <div className="space-y-2">
                <AnimatePresence>
                  {items.map((item, idx) => {
                    const rowSubtotal = Number(item.quantity || 0) * Number(item.unit_price || 0);
                    return (
                      <motion.div
                        key={idx}
                        layout
                        initial={{ opacity: 0, y: 6 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.96 }}
                        transition={SPRING_PHYSICS}
                        className="grid grid-cols-12 items-center gap-2"
                      >
                        <input
                          type="text"
                          required
                          placeholder="Nama barang"
                          value={item.item_name}
                          onChange={(e) => updateItem(idx, "item_name", e.target.value)}
                          className="col-span-5 rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-emerald-500"
                        />
                        <input
                          type="number"
                          min={0.01}
                          step="any"
                          required
                          value={item.quantity}
                          onChange={(e) => updateItem(idx, "quantity", Number(e.target.value))}
                          className="font-mono-num col-span-2 rounded-xl border border-slate-200 px-2.5 py-2 text-sm outline-none focus:border-emerald-500"
                        />
                        <input
                          type="number"
                          min={0}
                          step="any"
                          required
                          value={item.unit_price}
                          onChange={(e) => updateItem(idx, "unit_price", Number(e.target.value))}
                          className="font-mono-num col-span-2 rounded-xl border border-slate-200 px-2.5 py-2 text-sm outline-none focus:border-emerald-500"
                        />
                        <span className="font-mono-num col-span-2 text-right text-xs font-semibold text-zinc-700">
                          {formatRupiah(rowSubtotal)}
                        </span>
                        <button
                          type="button"
                          onClick={() => removeItem(idx)}
                          disabled={items.length <= 1}
                          aria-label="Hapus item"
                          className="col-span-1 flex items-center justify-center rounded-xl border border-red-200/80 py-2 text-red-600 transition hover:bg-red-50 disabled:opacity-40"
                        >
                          <Trash2 className="h-3.5 w-3.5" strokeWidth={1.75} />
                        </button>
                      </motion.div>
                    );
                  })}
                </AnimatePresence>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-100 pt-5">
              <div className="space-y-0.5">
                <div className="text-sm text-zinc-600">
                  Estimasi Total:{" "}
                  <strong className="font-mono-num text-lg font-bold text-zinc-900">
                    {formatRupiah(computedTotal)}
                  </strong>
                </div>
                {receiptTotal && Number(receiptTotal) > 0 && (
                  <div className="font-mono-num text-xs text-zinc-500">
                    Total tertulis di struk: {formatRupiah(receiptTotal)}
                  </div>
                )}
              </div>

              <MagneticButton>
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-xl bg-[#0d7c66] px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-[#0a6351] disabled:opacity-50 active:scale-[0.98]"
                >
                  {saving ? "Menyimpan..." : "Konfirmasi & Simpan Transaksi"}
                </button>
              </MagneticButton>
            </div>
          </form>
        </BentoSurface>
      </div>
    </div>
  );
}
