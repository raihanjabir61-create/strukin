"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft, Trash2 } from "lucide-react";
import Link from "next/link";
import { api, formatRupiah } from "@/services/api";
import type { Category, Transaction } from "@/types";
import { BentoSurface, MagneticButton, SkeletonBlock } from "@/components/MotionPrimitives";

export default function TransactionDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [tx, setTx] = useState<Transaction | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [storeName, setStoreName] = useState("");
  const [txDate, setTxDate] = useState("");
  const [categoryId, setCategoryId] = useState<number>(1);
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [detail, cats] = await Promise.all([
          api.getTransaction(params.id),
          api.getCategories(),
        ]);
        setTx(detail);
        setCategories(cats);
        setStoreName(detail.store_name);
        setTxDate(detail.transaction_date);
        setCategoryId(detail.category_id);
        setNotes(detail.notes || "");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Gagal memuat detail transaksi.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [params.id]);

  async function handleUpdate(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSavedNotice(null);
    try {
      const updated = await api.updateTransaction(params.id, {
        store_name: storeName,
        transaction_date: txDate,
        category_id: categoryId,
        notes,
      });
      setTx(updated);
      setSavedNotice("Perubahan transaksi berhasil disimpan.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memperbarui transaksi.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!confirm("Yakin ingin menghapus transaksi ini?")) return;
    try {
      await api.deleteTransaction(params.id);
      router.push("/transactions");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menghapus transaksi.");
    }
  }

  if (loading) return <SkeletonBlock className="h-80 w-full" />;
  if (error && !tx) {
    return (
      <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
        {error}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-1">
          <Link
            href="/transactions"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-zinc-500 hover:text-zinc-900"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Kembali ke Transaksi</span>
          </Link>
          <h1 className="text-3xl font-bold tracking-tight text-zinc-900">
            Detail Transaksi <span className="font-mono-num text-zinc-400">#{tx?.id}</span>
          </h1>
        </div>

        <button
          onClick={handleDelete}
          className="inline-flex items-center gap-1.5 rounded-2xl border border-red-200 bg-white px-4 py-2 text-xs font-semibold text-red-600 transition hover:bg-red-50 active:scale-[0.98]"
        >
          <Trash2 className="h-3.5 w-3.5" />
          <span>Hapus Transaksi</span>
        </button>
      </div>

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700">
          {error}
        </div>
      )}
      {savedNotice && (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-3.5 text-sm text-emerald-800">
          {savedNotice}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <BentoSurface className="lg:col-span-7" delay={0.04}>
          <form onSubmit={handleUpdate} className="space-y-5">
            <h2 className="text-base font-semibold text-zinc-900">Informasi Transaksi</h2>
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
                  className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Tanggal
                </label>
                <input
                  type="date"
                  required
                  value={txDate}
                  onChange={(e) => setTxDate(e.target.value)}
                  className="font-mono-num rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Kategori
                </label>
                <select
                  value={categoryId}
                  onChange={(e) => setCategoryId(Number(e.target.value))}
                  className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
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
                  Catatan
                </label>
                <input
                  type="text"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                />
              </div>
            </div>

            <MagneticButton>
              <button
                type="submit"
                disabled={saving}
                className="rounded-2xl bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-50 active:scale-[0.98]"
              >
                {saving ? "Menyimpan..." : "Simpan Perubahan"}
              </button>
            </MagneticButton>
          </form>
        </BentoSurface>

        <BentoSurface className="lg:col-span-5" delay={0.08}>
          <div className="flex items-center justify-between border-b border-slate-100 pb-4">
            <h2 className="text-base font-semibold text-zinc-900">Rincian Item</h2>
            <span className="font-mono-num text-lg font-bold text-zinc-900">
              {formatRupiah(tx?.total_amount || 0)}
            </span>
          </div>
          <ul className="mt-4 divide-y divide-slate-100 text-sm">
            {tx?.items.map((item, i) => (
              <li key={item.id ?? i} className="flex items-center justify-between py-3">
                <div className="pr-3">
                  <p className="font-medium text-zinc-800">{item.item_name}</p>
                  <p className="font-mono-num text-xs text-zinc-500">
                    {item.quantity} x {formatRupiah(item.unit_price)}
                  </p>
                </div>
                <span className="font-mono-num font-semibold text-zinc-900">
                  {formatRupiah(item.subtotal || 0)}
                </span>
              </li>
            ))}
          </ul>

          {tx && (
            <div className="mt-4 space-y-1.5 border-t border-slate-200/80 pt-3 text-xs text-zinc-600">
              <div className="flex justify-between">
                <span>Subtotal Barang</span>
                <span className="font-mono-num font-semibold">
                  {formatRupiah(tx.items_subtotal || tx.total_amount)}
                </span>
              </div>
              {Number(tx.discount_amount || 0) > 0 && (
                <div className="flex justify-between text-emerald-700">
                  <span>Diskon</span>
                  <span className="font-mono-num">-{formatRupiah(tx.discount_amount || 0)}</span>
                </div>
              )}
              {Number(tx.tax_amount || 0) > 0 && (
                <div className="flex justify-between">
                  <span>Pajak / PPN</span>
                  <span className="font-mono-num">+{formatRupiah(tx.tax_amount || 0)}</span>
                </div>
              )}
              {Number(tx.service_charge || 0) > 0 && (
                <div className="flex justify-between">
                  <span>Service Charge</span>
                  <span className="font-mono-num">+{formatRupiah(tx.service_charge || 0)}</span>
                </div>
              )}
              {Number(tx.other_charges || 0) > 0 && (
                <div className="flex justify-between">
                  <span>Biaya Tambahan</span>
                  <span className="font-mono-num">+{formatRupiah(tx.other_charges || 0)}</span>
                </div>
              )}
              {Number(tx.rounding_amount || 0) !== 0 && (
                <div className="flex justify-between">
                  <span>Pembulatan</span>
                  <span className="font-mono-num">{formatRupiah(tx.rounding_amount || 0)}</span>
                </div>
              )}
              <div className="flex justify-between border-t border-slate-100 pt-2 text-sm font-bold text-[#133446]">
                <span>Total Akhir</span>
                <span className="font-mono-num">{formatRupiah(tx.total_amount)}</span>
              </div>
            </div>
          )}
        </BentoSurface>
      </div>
    </div>
  );
}
