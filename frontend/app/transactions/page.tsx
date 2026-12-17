"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { Category, Transaction } from "@/types";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);

  const [storeName, setStoreName] = useState("");
  const [txDate, setTxDate] = useState(new Date().toISOString().slice(0, 10));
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
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Daftar Transaksi</h1>
          <p className="text-sm text-slate-500">Kelola transaksi hasil scan struk maupun input manual.</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
        >
          {showForm ? "Tutup Form" : "+ Tambah Manual"}
        </button>
      </div>

      {error && <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      {showForm && (
        <form onSubmit={handleCreate} className="rounded-xl border border-slate-200 bg-white p-5 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Tambah Transaksi Manual</h2>
          <div className="grid gap-4 sm:grid-cols-3">
            <input
              type="text"
              required
              placeholder="Nama toko"
              value={storeName}
              onChange={(e) => setStoreName(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="date"
              required
              value={txDate}
              onChange={(e) => setTxDate(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <select
              value={categoryId}
              onChange={(e) => setCategoryId(Number(e.target.value))}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            >
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <input
              type="text"
              required
              placeholder="Nama barang"
              value={itemName}
              onChange={(e) => setItemName(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="number"
              min={1}
              step="any"
              required
              placeholder="Jumlah"
              value={quantity}
              onChange={(e) => setQuantity(Number(e.target.value))}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="number"
              min={0}
              step="any"
              required
              placeholder="Harga satuan"
              value={unitPrice}
              onChange={(e) => setUnitPrice(Number(e.target.value))}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
          >
            Simpan Transaksi
          </button>
        </form>
      )}

      {loading ? (
        <p className="text-sm text-slate-500">Memuat transaksi...</p>
      ) : transactions.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-6 text-center text-sm text-slate-500">
          Belum ada transaksi. Silakan unggah foto struk atau tambah manual.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Tanggal</th>
                <th className="px-4 py-3">Toko</th>
                <th className="px-4 py-3">Kategori</th>
                <th className="px-4 py-3 text-right">Total</th>
                <th className="px-4 py-3 text-right">Aksi</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {transactions.map((tx) => (
                <tr key={tx.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 text-slate-600">{tx.transaction_date}</td>
                  <td className="px-4 py-3 font-medium text-slate-900">{tx.store_name}</td>
                  <td className="px-4 py-3 text-slate-600">{tx.category_name || "-"}</td>
                  <td className="px-4 py-3 text-right font-semibold text-slate-900">
                    {formatRupiah(tx.total_amount)}
                  </td>
                  <td className="px-4 py-3 text-right space-x-2">
                    <Link
                      href={`/transactions/${tx.id}`}
                      className="text-emerald-600 hover:underline font-medium"
                    >
                      Detail/Edit
                    </Link>
                    <button
                      onClick={() => handleDelete(tx.id)}
                      className="text-red-600 hover:underline font-medium"
                    >
                      Hapus
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
