"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Calendar } from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary } from "@/types";
import { BentoSurface, SkeletonBlock, SPRING_PHYSICS } from "@/components/MotionPrimitives";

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

  const maxCat = Math.max(...byCategory.map((c) => Number(c.total_amount)), 1);
  const totalNum = Number(summary?.total_expense || 0);
  const topCat = byCategory[0] || null;
  const topPct =
    totalNum > 0 && topCat ? Math.round((Number(topCat.total_amount) / totalNum) * 100) : 0;

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
            Laporan Pengeluaran Periode
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            Ringkasan pengeluaran terfilter berdasarkan bulan dan tahun.
          </p>
        </div>

        {mounted && (
          <div className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200/90 bg-white p-1 shadow-sm">
            <Calendar className="ml-2 h-3.5 w-3.5 text-slate-400" strokeWidth={1.9} />
            <select
              value={month}
              onChange={(e) => setMonth(Number(e.target.value))}
              className="rounded-lg bg-transparent px-2 py-1 text-xs font-semibold text-[#133446] outline-none"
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
              className="font-mono-num w-20 rounded-lg border border-slate-200 bg-[#f4f7f6] px-2 py-1 text-xs font-semibold text-[#133446] outline-none"
            />
          </div>
        )}
      </div>

      {error && (
        <BentoSurface className="border-red-200/80 bg-red-50/80">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-red-800">
            <span>{error}</span>
            <Link href="/login" className="font-semibold underline">
              Masuk di sini
            </Link>
          </div>
        </BentoSurface>
      )}

      {loading && <SkeletonBlock className="h-64 w-full" />}

      {summary && !loading && (
        <>
          <motion.section
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={SPRING_PHYSICS}
            className="grid grid-cols-1 overflow-hidden rounded-2xl border border-slate-200/90 bg-white shadow-[0_10px_30px_-15px_rgba(19,52,70,0.1)] lg:grid-cols-12"
          >
            <div className="p-4 sm:p-6 lg:col-span-7">
              <div className="grid grid-cols-2 gap-4 border-b border-slate-200/80 pb-4 sm:grid-cols-3">
                <div className="col-span-2 sm:col-span-1">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Total ({month}/{year})
                  </p>
                  <p className="font-mono-num mt-1 text-2xl font-bold text-[#133446]">
                    {formatRupiah(summary.total_expense)}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Transaksi
                  </p>
                  <p className="font-mono-num mt-1 text-2xl font-bold text-[#133446]">
                    {summary.transaction_count}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Rata-Rata
                  </p>
                  <p className="font-mono-num mt-1 text-lg font-bold text-[#133446]">
                    {formatRupiah(summary.average_expense)}
                  </p>
                </div>
              </div>

              <div className="pt-4">
                <h2 className="mb-3 text-sm font-bold text-[#133446]">Breakdown per Kategori</h2>
                {byCategory.length === 0 ? (
                  <p className="text-xs text-slate-500">Tidak ada transaksi pada periode ini.</p>
                ) : (
                  <div className="space-y-2.5">
                    {byCategory.map((c, idx) => {
                      const ratio = Math.max(0.04, Number(c.total_amount) / maxCat);
                      return (
                        <div
                          key={c.category_id}
                          className="grid grid-cols-12 items-center gap-2 text-xs"
                        >
                          <span className="col-span-5 truncate font-medium text-[#133446] sm:col-span-4">
                            {c.category_name}
                          </span>
                          <div className="col-span-4 h-3 overflow-hidden rounded bg-slate-100 sm:col-span-5">
                            <motion.div
                              initial={{ scaleX: 0 }}
                              animate={{ scaleX: ratio }}
                              transition={{ ...SPRING_PHYSICS, delay: idx * 0.04 }}
                              style={{ transformOrigin: "left" }}
                              className={`h-full w-full rounded ${
                                idx === 0 ? "bg-[#133446]" : "bg-[#0d7c66]"
                              }`}
                            />
                          </div>
                          <span className="font-mono-num col-span-3 text-right font-semibold text-[#133446]">
                            {formatRupiah(c.total_amount)}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>

            <div className="flex flex-col justify-between border-t border-slate-200/80 bg-[#edf4f2] p-4 sm:p-6 lg:col-span-5 lg:border-l lg:border-t-0">
              <div className="space-y-3">
                <p className="text-xs font-semibold text-slate-600">Kategori Dominan Periode Ini</p>
                <div className="flex items-baseline justify-between gap-2">
                  <p className="text-xl font-bold text-[#133446]">
                    {topCat ? topCat.category_name : "Belum Ada Transaksi"}
                  </p>
                  <span className="font-mono-num text-lg font-bold text-[#0d7c66]">
                    {topPct}%
                  </span>
                </div>
                <div className="flex h-2.5 w-full overflow-hidden rounded-md bg-slate-200">
                  <div style={{ width: `${topPct}%` }} className="h-full bg-[#133446]" />
                  <div style={{ width: `${100 - topPct}%` }} className="h-full bg-[#b7cbc6]" />
                </div>
                <p className="text-xs leading-relaxed text-slate-600">
                  {topCat
                    ? `Total ${formatRupiah(topCat.total_amount)} tercatat pada kategori ${
                        topCat.category_name
                      } selama bulan ${month}/${year}.`
                    : `Pilih bulan lain (misal Bulan 8 / 2026) untuk melihat riwayat periode sebelumnya.`}
                </p>
              </div>
            </div>
          </motion.section>

          <section className="space-y-2.5">
            <h2 className="text-lg font-bold tracking-tight text-[#133446]">
              Daftar Transaksi Periode Ini
            </h2>
            <div className="overflow-hidden rounded-2xl border border-slate-200/90 bg-white">
              {recent.length === 0 ? (
                <p className="p-6 text-center text-sm text-slate-500">
                  Tidak ada transaksi pada periode {month}/{year}.
                </p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="border-b border-slate-200/80 bg-[#f9fbfb] text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                      <tr>
                        <th className="px-4 py-3">Toko</th>
                        <th className="px-4 py-3">Tanggal</th>
                        <th className="hidden px-4 py-3 sm:table-cell">Kategori</th>
                        <th className="px-4 py-3 text-right">Total</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {recent.map((r) => (
                        <tr key={r.id} className="hover:bg-[#f4f7f6]/70">
                          <td className="px-4 py-3 font-semibold text-[#133446]">
                            <Link href={`/transactions/${r.id}`} className="hover:underline">
                              {r.store_name}
                            </Link>
                          </td>
                          <td className="font-mono-num px-4 py-3 text-xs text-slate-600">
                            {r.transaction_date}
                          </td>
                          <td className="hidden px-4 py-3 sm:table-cell">
                            <span className="rounded-md bg-[#edf4f2] px-2 py-0.5 text-xs font-medium text-[#133446]">
                              {r.category_name}
                            </span>
                          </td>
                          <td className="font-mono-num px-4 py-3 text-right font-bold text-[#133446]">
                            {formatRupiah(r.total_amount)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        </>
      )}
    </div>
  );
}
