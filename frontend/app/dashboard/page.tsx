"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary, Transaction } from "@/types";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [categories, setCategories] = useState<CategoryBreakdownItem[]>([]);
  const [recent, setRecent] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!getToken()) {
      setLoading(false);
      setError("Silakan masuk terlebih dahulu untuk melihat data pengeluaran pribadi Anda.");
      return;
    }

    async function load() {
      try {
        const [sumRes, catRes, txRes] = await Promise.all([
          api.getDashboardSummary(),
          api.getDashboardCategories(),
          api.getTransactions(),
        ]);
        setSummary(sumRes);
        setCategories(catRes);
        setRecent(txRes.slice(0, 5));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Gagal memuat dashboard.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard Pengeluaran</h1>
          <p className="text-sm text-slate-500">Ringkasan transaksi yang dihitung secara deterministik.</p>
        </div>
        <div className="flex gap-2">
          <Link
            href="/receipts/upload"
            className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
          >
            + Scan Struk Baru
          </Link>
          <Link
            href="/transactions"
            className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Kelola Transaksi
          </Link>
        </div>
      </div>

      {loading && <p className="text-sm text-slate-500">Memuat ringkasan dashboard...</p>}
      {error && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          {error}{" "}
          <Link href="/login" className="font-semibold underline">
            Masuk di sini
          </Link>
        </div>
      )}

      {summary && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-medium uppercase text-slate-500">Total Pengeluaran</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">
                {formatRupiah(summary.total_expense)}
              </p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-medium uppercase text-slate-500">Jumlah Transaksi</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">{summary.transaction_count}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-medium uppercase text-slate-500">Rata-Rata Transaksi</p>
              <p className="mt-2 text-2xl font-bold text-slate-900">
                {formatRupiah(summary.average_expense)}
              </p>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="text-base font-semibold text-slate-900">Pengeluaran per Kategori</h2>
              {categories.length === 0 ? (
                <p className="mt-3 text-sm text-slate-500">Belum ada data kategori.</p>
              ) : (
                <ul className="mt-4 space-y-3">
                  {categories.map((cat) => (
                    <li key={cat.category_id} className="flex items-center justify-between text-sm">
                      <span className="text-slate-700">
                        {cat.category_name} ({cat.transaction_count}x)
                      </span>
                      <span className="font-semibold text-slate-900">
                        {formatRupiah(cat.total_amount)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="text-base font-semibold text-slate-900">Transaksi Terbaru</h2>
              {recent.length === 0 ? (
                <p className="mt-3 text-sm text-slate-500">Belum ada transaksi tercatat.</p>
              ) : (
                <ul className="mt-4 space-y-3">
                  {recent.map((tx) => (
                    <li key={tx.id} className="flex items-center justify-between text-sm">
                      <div>
                        <Link
                          href={`/transactions/${tx.id}`}
                          className="font-medium text-emerald-700 hover:underline"
                        >
                          {tx.store_name}
                        </Link>
                        <p className="text-xs text-slate-500">
                          {tx.transaction_date} • {tx.category_name}
                        </p>
                      </div>
                      <span className="font-semibold text-slate-900">
                        {formatRupiah(tx.total_amount)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
