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

  const [discountAmount, setDiscountAmount] = useState<number>(0);
  const [taxAmount, setTaxAmount] = useState<number>(0);
  const [serviceCharge, setServiceCharge] = useState<number>(0);
  const [otherCharges, setOtherCharges] = useState<number>(0);
  const [roundingAmount, setRoundingAmount] = useState<number>(0);
  const [taxIncluded, setTaxIncluded] = useState<boolean>(false);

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
          setDiscountAmount(Number(res.extracted_data.discount_amount || 0));
          setTaxAmount(Number(res.extracted_data.tax_amount || 0));
          setServiceCharge(Number(res.extracted_data.service_charge || 0));
          setOtherCharges(Number(res.extracted_data.other_charges || 0));
          setRoundingAmount(Number(res.extracted_data.rounding_amount || 0));
          setTaxIncluded(Boolean(res.extracted_data.tax_included));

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

  const itemsSubtotal = items.reduce(
    (sum, item) => sum + Number(item.quantity || 0) * Number(item.unit_price || 0),
    0
  );
  const computedTotal =
    itemsSubtotal -
    Number(discountAmount || 0) +
    (taxIncluded ? 0 : Number(taxAmount || 0) + Number(serviceCharge || 0)) +
    Number(otherCharges || 0) +
    Number(roundingAmount || 0);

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
        discount_amount: Number(discountAmount || 0),
        tax_amount: Number(taxAmount || 0),
        service_charge: Number(serviceCharge || 0),
        other_charges: Number(otherCharges || 0),
        rounding_amount: Number(roundingAmount || 0),
        tax_included: taxIncluded,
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
  const unidentified = data?.extracted_data?.unidentified_fields || [];
  const hasMismatch =
    receiptTotal && Number(receiptTotal) > 0 && Math.abs(computedTotal - Number(receiptTotal)) > 5;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
            Review & Koreksi Hasil Struk
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 sm:text-sm">
            Periksa nama toko, daftar barang, komponen biaya, dan total akhir sebelum disimpan.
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
        <div className="flex items-start gap-2.5 rounded-2xl border border-emerald-200/80 bg-emerald-50/70 p-3.5 text-sm text-emerald-900">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" strokeWidth={2} />
          <div>
            <strong>Catatan Evaluator:</strong> {data.evaluation.notes}
          </div>
        </div>
      )}

      {(warnings.length > 0 || unidentified.length > 0) && (
        <div className="flex items-start gap-2.5 rounded-2xl border border-amber-200/80 bg-amber-50/80 p-3.5 text-sm text-amber-900">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" strokeWidth={2} />
          <div className="space-y-1">
            <strong>Perlu Pemeriksaan Pengguna:</strong>
            <ul className="list-disc pl-5 text-xs sm:text-sm">
              {warnings.map((w, idx) => (
                <li key={idx}>{w}</li>
              ))}
              {unidentified.length > 0 && (
                <li>Field belum teridentifikasi otomatis: {unidentified.join(", ")}.</li>
              )}
            </ul>
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <BentoSurface className="lg:col-span-4 lg:sticky lg:top-20" delay={0.04}>
          <h2 className="text-sm font-semibold text-[#133446]">Teks Mentah OCR</h2>
          <pre className="font-mono-num mt-3 max-h-[540px] overflow-auto whitespace-pre-wrap rounded-xl border border-slate-200/70 bg-slate-50 p-3.5 text-xs leading-relaxed text-zinc-700">
            {data?.ocr_text || "Tidak ada teks OCR."}
          </pre>
        </BentoSurface>

        <BentoSurface className="lg:col-span-8" delay={0.08}>
          <form onSubmit={handleConfirm} className="space-y-5">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Nama Toko
                </label>
                <input
                  type="text"
                  required
                  value={storeName}
                  onChange={(e) => setStoreName(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-[#0d7c66]"
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Tanggal Transaksi
                </label>
                <input
                  type="date"
                  required
                  value={txDate}
                  onChange={(e) => setTxDate(e.target.value)}
                  className="font-mono-num w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-[#0d7c66]"
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Kategori
                </label>
                <select
                  value={categoryId}
                  onChange={(e) => setCategoryId(Number(e.target.value))}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-[#0d7c66]"
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Catatan (Opsional)
                </label>
                <input
                  type="text"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm text-zinc-900 outline-none focus:border-[#0d7c66]"
                />
              </div>
            </div>

            {/* Daftar Barang */}
            <div className="space-y-3 border-t border-slate-100 pt-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-[#133446]">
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
                          className="col-span-5 rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                        />
                        <input
                          type="number"
                          min={0.01}
                          step="any"
                          required
                          value={item.quantity}
                          onChange={(e) => updateItem(idx, "quantity", Number(e.target.value))}
                          className="font-mono-num col-span-2 rounded-xl border border-slate-200 px-2.5 py-2 text-sm outline-none focus:border-[#0d7c66]"
                        />
                        <input
                          type="number"
                          min={0}
                          step="any"
                          required
                          value={item.unit_price}
                          onChange={(e) => updateItem(idx, "unit_price", Number(e.target.value))}
                          className="font-mono-num col-span-2 rounded-xl border border-slate-200 px-2.5 py-2 text-sm outline-none focus:border-[#0d7c66]"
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

            {/* Komponen Biaya & Potongan */}
            <div className="space-y-3 rounded-2xl border border-slate-200/80 bg-[#f4f7f6] p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#133446]">
                  Komponen Biaya & Penyesuaian
                </h3>
                <label className="inline-flex cursor-pointer items-center gap-2 text-xs text-slate-600">
                  <input
                    type="checkbox"
                    checked={taxIncluded}
                    onChange={(e) => setTaxIncluded(e.target.checked)}
                    className="rounded border-slate-300 text-[#0d7c66]"
                  />
                  <span>Pajak/service sudah termasuk di harga barang</span>
                </label>
              </div>

              <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
                <div className="flex flex-col gap-1">
                  <label className="text-[11px] font-semibold text-slate-600">Diskon (-)</label>
                  <input
                    type="number"
                    min={0}
                    step="any"
                    value={discountAmount}
                    onChange={(e) => setDiscountAmount(Number(e.target.value))}
                    className="font-mono-num rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-sm outline-none focus:border-[#0d7c66]"
                  />
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-[11px] font-semibold text-slate-600">Pajak / PPN (+)</label>
                  <input
                    type="number"
                    min={0}
                    step="any"
                    value={taxAmount}
                    onChange={(e) => setTaxAmount(Number(e.target.value))}
                    className="font-mono-num rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-sm outline-none focus:border-[#0d7c66]"
                  />
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-[11px] font-semibold text-slate-600">Service (+)</label>
                  <input
                    type="number"
                    min={0}
                    step="any"
                    value={serviceCharge}
                    onChange={(e) => setServiceCharge(Number(e.target.value))}
                    className="font-mono-num rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-sm outline-none focus:border-[#0d7c66]"
                  />
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-[11px] font-semibold text-slate-600">Biaya Lain (+)</label>
                  <input
                    type="number"
                    min={0}
                    step="any"
                    value={otherCharges}
                    onChange={(e) => setOtherCharges(Number(e.target.value))}
                    className="font-mono-num rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-sm outline-none focus:border-[#0d7c66]"
                  />
                </div>
                <div className="flex flex-col gap-1">
                  <label className="text-[11px] font-semibold text-slate-600">Pembulatan (+/-)</label>
                  <input
                    type="number"
                    step="any"
                    value={roundingAmount}
                    onChange={(e) => setRoundingAmount(Number(e.target.value))}
                    className="font-mono-num rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-sm outline-none focus:border-[#0d7c66]"
                  />
                </div>
              </div>
            </div>

            {/* Ringkasan Kalkulasi Total Akhir */}
            <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-100 pt-4">
              <div className="space-y-1 text-xs text-slate-600">
                <div className="font-mono-num">
                  Subtotal Barang: <strong>{formatRupiah(itemsSubtotal)}</strong>
                  {discountAmount > 0 && ` - Diskon ${formatRupiah(discountAmount)}`}
                  {!taxIncluded && taxAmount > 0 && ` + Pajak ${formatRupiah(taxAmount)}`}
                  {!taxIncluded && serviceCharge > 0 && ` + Service ${formatRupiah(serviceCharge)}`}
                  {otherCharges > 0 && ` + Biaya Lain ${formatRupiah(otherCharges)}`}
                  {roundingAmount !== 0 && ` + Pembulatan ${formatRupiah(roundingAmount)}`}
                </div>
                <div className="text-sm text-[#133446]">
                  Total Akhir Pembayaran:{" "}
                  <strong className="font-mono-num text-lg font-bold">
                    {formatRupiah(computedTotal)}
                  </strong>
                </div>
                {receiptTotal && Number(receiptTotal) > 0 && (
                  <div
                    className={`font-mono-num text-xs ${
                      hasMismatch ? "font-semibold text-amber-700" : "text-slate-500"
                    }`}
                  >
                    Total tertulis di struk: {formatRupiah(receiptTotal)}
                    {hasMismatch && " (terdapat selisih — periksa kembali item atau biaya)"}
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
