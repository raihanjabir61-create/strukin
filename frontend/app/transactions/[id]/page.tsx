"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, formatRupiah } from "@/services/api";
import type { Category, Transaction } from "@/types";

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
    try {
      const updated = await api.updateTransaction(params.id, {
        store_name: storeName,
        transaction_date: txDate,
        category_id: categoryId,
        notes,
      });
      setTx(updated);
      alert("Transaksi berhasil diperbarui.");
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

  if (loading) return <p className="text-sm text-slate-500">Memuat detail transaksi...</p>;
  if (error && !tx) return <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">{error}</div>;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Detail Transaksi #{tx?.id}</h1>
        <button
          onClick={handleDelete}
          className="rounded-md border border-red-300 px-3 py-1.5 text-sm font-medium text-red-600 hover:bg-red-50"
        >
          Hapus Transaksi
        </button>
      </div>

      {error && <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      <form onSubmit={handleUpdate} className="space-y-4 rounded-xl border border-slate-200 bg-white p-5">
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
            <label className="block text-sm font-medium text-slate-700">Tanggal</label>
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
            <label className="block text-sm font-medium text-slate-700">Catatan</label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
        >
          {saving ? "Menyimpan..." : "Simpan Perubahan"}
        </button>
      </form>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Rincian Item</h2>
          <span className="text-base font-bold text-slate-900">
            Total: {formatRupiah(tx?.total_amount || 0)}
          </span>
        </div>
        <ul className="mt-3 divide-y divide-slate-100 text-sm">
          {tx?.items.map((item, i) => (
            <li key={item.id ?? i} className="flex justify-between py-2">
              <span>
                {item.item_name} ({item.quantity} x {formatRupiah(item.unit_price)})
              </span>
              <span className="font-medium">{formatRupiah(item.subtotal || 0)}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
