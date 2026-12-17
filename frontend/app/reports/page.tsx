"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Calendar } from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary } from "@/types";
import { BentoSurface, SkeletonBlock } from "@/components/MotionPrimitives";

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
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-zinc-900">
            Laporan Pengeluaran Periode
          </h1>
          <p className="mt-1 text-sm text-zinc-500">
            Ringkasan pengeluaran berdasarkan bulan dan tahun terpilih.
          </p>
        </div>

        {mounted && (
          <div className="flex items-center gap-2 rounded-2xl border border-slate-200/80 bg-white p-1.5 shadow-sm">
            <Calendar className="ml-2 h-4 w-4 text-zinc-400" strokeWidth={1.75} />
            <select
              value={month}
              onChange={(e) => setMonth(Number(e.target.value))}
              className="rounded-xl bg-transparent px-2.5 py-1.5 text-sm font-medium text-zinc-800 outline-none"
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
              className="font-mono-num w-20 rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-sm font-medium outline-none"
            />
          </div>
        )}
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

      {loading && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <SkeletonBlock className="h-36 lg:col-span-7" />
          <SkeletonBlock className="h-36 lg:col-span-5" />
          <SkeletonBlock className="h-64 lg:col-span-12" />
        </div>
      )}

      {summary && !loading && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <BentoSurface className="lg:col-span-7" delay={0.04}>
              <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                Total Periode ({month}/{year})
              </p>
              <p className="font-mono-num mt-3 text-4xl font-bold tracking-tight text-zinc-900">
                {formatRupiah(summary.total_expense)}
              </p>
            </BentoSurface>

            <BentoSurface className="flex items-center justify-between lg:col-span-5" delay={0.08}>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                  Transaksi
                </p>
                <p className="font-mono-num mt-1 text-3xl font-bold text-zinc-900">
                  {summary.transaction_count}
                </p>
              </div>
              <div className="text-right">
                <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                  Rata-Rata
                </p>
                <p className="font-mono-num mt-1 text-xl font-bold text-zinc-900">
                  {formatRupiah(summary.average_expense)}
                </p>
              </div>
            </BentoSurface>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <BentoSurface className="lg:col-span-5" delay={0.12}>
              <h2 className="text-base font-semibold text-zinc-900">Breakdown per Kategori</h2>
              {byCategory.length === 0 ? (
                <p className="mt-4 text-sm text-zinc-500">Tidak ada transaksi pada periode ini.</p>
              ) : (
                <ul className="mt-4 divide-y divide-slate-100 text-sm">
                  {byCategory.map((c) => (
                    <li key={c.category_id} className="flex justify-between py-2.5">
                      <span className="text-zinc-700">{c.category_name}</span>
                      <span className="font-mono-num font-semibold text-zinc-900">
                        {formatRupiah(c.total_amount)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </BentoSurface>

            <BentoSurface className="lg:col-span-7" delay={0.16}>
              <h2 className="text-base font-semibold text-zinc-900">Daftar Transaksi Periode Ini</h2>
              {recent.length === 0 ? (
                <p className="mt-4 text-sm text-zinc-500">Kosong pada periode terpilih.</p>
              ) : (
                <ul className="mt-4 divide-y divide-slate-100 text-sm">
                  {recent.map((r) => (
                    <li key={r.id} className="flex items-center justify-between py-2.5">
                      <div>
                        <span className="font-medium text-zinc-900">{r.store_name}</span>
                        <span className="font-mono-num ml-2 text-xs text-zinc-500">
                          {r.transaction_date}
                        </span>
                      </div>
                      <span className="font-mono-num font-semibold text-zinc-900">
                        {formatRupiah(r.total_amount)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </BentoSurface>
          </div>
        </div>
      )}
    </div>
  );
}
