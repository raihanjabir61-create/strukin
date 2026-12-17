"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary } from "@/types";

export default function ReportsPage() {
  const [mounted, setMounted] = useState(false);
  const [month, setMonth] = useState(12);
  const [year, setYear] = useState(2026);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [byCategory, setByCategory] = useState<CategoryBreakdownItem[]>([]);
  const [recent, setRecent] = useState<
    Array<{
      id: number;
      transaction_date: string;
      store_name: string;
      category_name: string;
      total_amount: string;
    }>
  >([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadReport(m: number, y: number) {
    if (!getToken()) {
      setLoading(false);
      setError("Silakan masuk terlebih dahulu untuk melihat laporan pengeluaran.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await api.getMonthlyReport(m, y);
      setSummary(res.summary);
      setByCategory(res.by_category);
      setRecent(res.recent_transactions);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat laporan bulanan.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const now = new Date();
    setMonth(now.getMonth() + 1);
    setYear(now.getFullYear());
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted) return;
    loadReport(month, year);
  }, [month, year, mounted]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Laporan Pengeluaran Periode</h1>
          <p className="text-sm text-slate-500">Ringkasan pengeluaran berdasarkan bulan dan tahun.</p>
        </div>

        {mounted && (
          <div className="flex gap-2">
            <select
              value={month}
              onChange={(e) => setMonth(Number(e.target.value))}
              className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {Array.from({ length: 12 }, (_, idx) => idx + 1).map((m) => (
                <option key={m} value={m}>
                  Bulan {m}
                </option>
              ))}
            </select>
            <input
              type="number"
              min={2020}
              max={2100}
              value={year}
              onChange={(e) => setYear(Number(e.target.value))}
              className="w-24 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            />
          </div>
        )}
      </div>

      {error && (
        <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">
          {error}{" "}
          <Link href="/login" className="font-semibold underline">
            Masuk di sini
          </Link>
        </div>
      )}
      {loading && <p className="text-sm text-slate-500">Memuat laporan...</p>}

      {summary && !loading && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs uppercase text-slate-500">Total Periode</p>
              <p className="mt-2 text-2xl font-bold">{formatRupiah(summary.total_expense)}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs uppercase text-slate-500">Jumlah Transaksi</p>
              <p className="mt-2 text-2xl font-bold">{summary.transaction_count}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <p className="text-xs uppercase text-slate-500">Rata-Rata</p>
              <p className="mt-2 text-2xl font-bold">{formatRupiah(summary.average_expense)}</p>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="text-base font-semibold">Breakdown per Kategori</h2>
              {byCategory.length === 0 ? (
                <p className="mt-3 text-sm text-slate-500">Tidak ada transaksi pada periode ini.</p>
              ) : (
                <ul className="mt-3 space-y-2 text-sm">
                  {byCategory.map((c) => (
                    <li key={c.category_id} className="flex justify-between">
                      <span>{c.category_name}</span>
                      <span className="font-semibold">{formatRupiah(c.total_amount)}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="text-base font-semibold">Daftar Transaksi Periode Ini</h2>
              {recent.length === 0 ? (
                <p className="mt-3 text-sm text-slate-500">Kosong.</p>
              ) : (
                <ul className="mt-3 space-y-2 text-sm">
                  {recent.map((r) => (
                    <li key={r.id} className="flex justify-between">
                      <span>
                        {r.transaction_date} — {r.store_name}
                      </span>
                      <span className="font-semibold">{formatRupiah(r.total_amount)}</span>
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
