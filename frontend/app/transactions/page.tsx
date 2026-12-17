"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight, Plus, Receipt, Trash2, X } from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { Category, Transaction } from "@/types";
import {
  BentoSurface,
  MagneticButton,
  SkeletonBlock,
  SPRING_PHYSICS,
} from "@/components/MotionPrimitives";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);

  const [storeName, setStoreName] = useState("");
  const [txDate, setTxDate] = useState("");
  const [categoryId, setCategoryId] = useState<number>(1);
  const [itemName, setItemName] = useState("");
  const [quantity, setQuantity] = useState<number>(1);
  const [unitPrice, setUnitPrice] = useState<number>(0);

  async function loadData() {
    if (!getToken()) {
      setLoading(false);
      setError("Silakan masuk terlebih dahulu untuk melihat daftar transaksi.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const [txs, cats] = await Promise.all([api.getTransactions(), api.getCategories()]);
      setTransactions(txs);
      setCategories(cats);
      if (cats.length > 0) setCategoryId(cats[0].id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat daftar transaksi.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setTxDate(new Date().toISOString().slice(0, 10));
    loadData();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api.createTransaction({
        category_id: categoryId,
        transaction_date: txDate,
        store_name: storeName,
        items: [{ item_name: itemName, quantity, unit_price: unitPrice }],
      });
      setShowForm(false);
      setStoreName("");
      setItemName("");
      setQuantity(1);
      setUnitPrice(0);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menambah transaksi.");
    }
  }

  async function handleDelete(id: number) {
    if (!confirm("Hapus transaksi ini?")) return;
    try {
      await api.deleteTransaction(id);
      setTransactions((prev) => prev.filter((t) => t.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menghapus transaksi.");
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">Daftar Transaksi</h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            Kelola seluruh transaksi hasil scan struk maupun pencatatan manual.
          </p>
        </div>

        <MagneticButton>
          <button
            onClick={() => setShowForm(!showForm)}
            className="inline-flex items-center gap-2 rounded-xl bg-[#0d7c66] px-4 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-[#0a6351] active:scale-[0.98]"
          >
            {showForm ? <X className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
            <span>{showForm ? "Tutup Form" : "Tambah Manual"}</span>
          </button>
        </MagneticButton>
      </div>

      {error && (
        <BentoSurface className="border-red-200/80 bg-red-50/80 p-5">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-red-800">
            <span>{error}</span>
            <Link href="/login" className="font-semibold underline">
              Masuk di sini
            </Link>
          </div>
        </BentoSurface>
      )}

      <AnimatePresence>
        {showForm && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={SPRING_PHYSICS}
          >
            <BentoSurface>
              <form onSubmit={handleCreate} className="space-y-5">
                <h2 className="text-base font-semibold text-zinc-900">Tambah Transaksi Manual</h2>
                <div className="grid gap-4 sm:grid-cols-3">
                  <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                      Nama Toko
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="Contoh: Minimarket Nusantara"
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
                </div>

                <div className="grid gap-4 sm:grid-cols-3">
                  <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                      Nama Barang
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="Contoh: Kopi Susu"
                      value={itemName}
                      onChange={(e) => setItemName(e.target.value)}
                      className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                    />
                  </div>
                  <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                      Jumlah
                    </label>
                    <input
                      type="number"
                      min={1}
                      step="any"
                      required
                      value={quantity}
                      onChange={(e) => setQuantity(Number(e.target.value))}
                      className="font-mono-num rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                    />
                  </div>
                  <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                      Harga Satuan
                    </label>
                    <input
                      type="number"
                      min={0}
                      step="any"
                      required
                      value={unitPrice}
                      onChange={(e) => setUnitPrice(Number(e.target.value))}
                      className="font-mono-num rounded-xl border border-slate-200 px-3.5 py-2 text-sm outline-none focus:border-emerald-500"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  className="rounded-xl bg-[#0d7c66] px-5 py-2 text-xs font-semibold text-white transition hover:bg-[#0a6351] active:scale-[0.98]"
                >
                  Simpan Transaksi
                </button>
              </form>
            </BentoSurface>
          </motion.div>
        )}
      </AnimatePresence>

      {loading ? (
        <SkeletonBlock className="h-64 w-full" />
      ) : transactions.length === 0 ? (
        <BentoSurface className="text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-100 text-zinc-500">
            <Receipt className="h-5 w-5" strokeWidth={1.75} />
          </div>
          <p className="mt-3 text-sm text-zinc-500">
            Belum ada transaksi. Unggah foto struk atau buat transaksi manual.
          </p>
        </BentoSurface>
      ) : (
        <BentoSurface className="overflow-hidden p-0 sm:p-0" delay={0.05}>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200/70 bg-slate-50/70 text-[11px] font-semibold uppercase tracking-wider text-zinc-500">
                <tr>
                  <th className="px-6 py-4">Tanggal</th>
                  <th className="px-6 py-4">Toko</th>
                  <th className="px-6 py-4">Kategori</th>
                  <th className="px-6 py-4 text-right">Total</th>
                  <th className="px-6 py-4 text-right">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {transactions.map((tx) => (
                  <tr key={tx.id} className="transition hover:bg-slate-50/70">
                    <td className="font-mono-num px-6 py-4 text-xs text-zinc-500">
                      {tx.transaction_date}
                    </td>
                    <td className="px-6 py-4 font-semibold text-zinc-900">{tx.store_name}</td>
                    <td className="px-6 py-4">
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-zinc-700">
                        {tx.category_name || "-"}
                      </span>
                    </td>
                    <td className="font-mono-num px-6 py-4 text-right font-bold text-zinc-900">
                      {formatRupiah(tx.total_amount)}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <div className="inline-flex items-center gap-3">
                        <Link
                          href={`/transactions/${tx.id}`}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-[#0d7c66] hover:underline"
                        >
                          <span>Detail</span>
                          <ArrowRight className="h-3 w-3" />
                        </Link>
                        <button
                          onClick={() => handleDelete(tx.id)}
                          aria-label="Hapus transaksi"
                          className="inline-flex items-center gap-1 text-xs font-semibold text-red-600 hover:underline"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </BentoSurface>
      )}
    </div>
  );
}
