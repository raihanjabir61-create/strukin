"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowUpRight, Plus, ScanLine } from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary, Transaction } from "@/types";
import {
  BentoSurface,
  LivePulseDot,
  MagneticButton,
  SkeletonBlock,
  SPRING_PHYSICS,
} from "@/components/MotionPrimitives";

export default function DashboardPage() {
  const [periodMode, setPeriodMode] = useState<"all" | "month">("all");
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [categories, setCategories] = useState<CategoryBreakdownItem[]>([]);
  const [recent, setRecent] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!getToken()) {
      setLoading(false);
      setError("Masuk terlebih dahulu untuk melihat ringkasan pengeluaran pribadi Anda.");
      return;
    }

    let active = true;
    async function load() {
      setLoading(true);
      try {
        const now = new Date();
        const m = periodMode === "month" ? now.getMonth() + 1 : undefined;
        const y = periodMode === "month" ? now.getFullYear() : undefined;

        const [sumRes, catRes, txRes] = await Promise.all([
          api.getDashboardSummary(m, y),
          api.getDashboardCategories(m, y),
          api.getTransactions(m && y ? { month: m, year: y } : undefined),
        ]);
        if (!active) return;
        setSummary(sumRes);
        setCategories(catRes);
        setRecent(txRes.slice(0, 8));
        setError(null);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Gagal memuat dashboard.");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [periodMode]);

  const totalNum = Number(summary?.total_expense || 0);
  const maxCategoryAmount = Math.max(...categories.map((c) => Number(c.total_amount)), 1);
  const topCategory = categories[0] || null;
  const topAmount = Number(topCategory?.total_amount || 0);
  const otherAmount = Math.max(0, totalNum - topAmount);
  const topPct = totalNum > 0 ? Math.round((topAmount / totalNum) * 100) : 0;
  const otherPct = totalNum > 0 ? 100 - topPct : 0;

  return (
    <div className="space-y-5">
      {/* Header Row ala referensi audio.jpg */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#0d7c66]">
            <LivePulseDot active={!error && !loading} />
            <span>Ringkasan Deterministik</span>
          </div>
          <h1 className="mt-0.5 text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
            Dashboard Pengeluaran
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            {periodMode === "all"
              ? "Akumulasi seluruh transaksi tercatat"
              : "Ringkasan transaksi bulan berjalan"}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-xl border border-slate-200/90 bg-[#e9efee] p-1">
            <button
              type="button"
              onClick={() => setPeriodMode("all")}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                periodMode === "all"
                  ? "bg-[#133446] text-white shadow-sm"
                  : "text-slate-600 hover:text-[#133446]"
              }`}
            >
              Semua Periode
            </button>
            <button
              type="button"
              onClick={() => setPeriodMode("month")}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                periodMode === "month"
                  ? "bg-[#133446] text-white shadow-sm"
                  : "text-slate-600 hover:text-[#133446]"
              }`}
            >
              Bulan Ini
            </button>
          </div>

          <Link
            href="/transactions"
            className="inline-flex items-center gap-1 rounded-xl border border-slate-200/90 bg-white px-3 py-2 text-xs font-semibold text-[#133446] transition hover:bg-slate-50"
          >
            <span>Transaksi</span>
            <ArrowUpRight className="h-3.5 w-3.5 text-slate-400" />
          </Link>
        </div>
      </div>

      {loading && (
        <div className="space-y-4">
          <SkeletonBlock className="h-72 w-full" />
          <SkeletonBlock className="h-48 w-full" />
        </div>
      )}

      {error && (
        <BentoSurface className="border-amber-200/80 bg-amber-50/70">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm font-medium text-amber-900">{error}</p>
            <Link
              href="/login"
              className="rounded-lg bg-[#133446] px-4 py-2 text-xs font-semibold text-white transition hover:bg-[#0e2634]"
            >
              Masuk ke Akun
            </Link>
          </div>
        </BentoSurface>
      )}

      {summary && !loading && (
        <>
          {/* Unified Split Analytical Panel (Left White 7 cols + Right Sage-Teal 5 cols) */}
          <motion.section
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={SPRING_PHYSICS}
            className="grid grid-cols-1 overflow-hidden rounded-2xl border border-slate-200/90 bg-white shadow-[0_10px_30px_-15px_rgba(19,52,70,0.1)] lg:grid-cols-12"
          >
            {/* Left White Panel */}
            <div className="flex flex-col justify-between p-4 sm:p-6 lg:col-span-7">
              {/* Top KPI Strip */}
              <div className="grid grid-cols-2 gap-4 border-b border-slate-200/80 pb-4 sm:grid-cols-3">
                <div className="col-span-2 sm:col-span-1">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Total Pengeluaran
                  </p>
                  <p className="font-mono-num mt-1 text-2xl font-bold tracking-tight text-[#133446] sm:text-[26px]">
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
                  <p className="font-mono-num mt-1 text-lg font-bold text-[#133446] sm:text-xl">
                    {formatRupiah(summary.average_expense)}
                  </p>
                </div>
              </div>

              {/* Horizontal Category Bar Chart */}
              <div className="pt-4">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-sm font-bold text-[#133446]">Pengeluaran per Kategori</h2>
                  <div className="flex items-center gap-3 text-[11px] font-medium text-slate-500">
                    <span className="inline-flex items-center gap-1.5">
                      <span className="h-2.5 w-2.5 rounded-sm bg-[#133446]" />
                      Terbesar
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <span className="h-2.5 w-2.5 rounded-sm bg-[#0d7c66]" />
                      Kategori Lain
                    </span>
                  </div>
                </div>

                {categories.length === 0 ? (
                  <div className="rounded-xl border border-dashed border-slate-200 p-5 text-center text-xs text-slate-500">
                    Belum ada pengeluaran pada periode ini.
                  </div>
                ) : (
                  <div className="space-y-2.5">
                    {categories.map((cat, idx) => {
                      const ratio = Math.max(
                        0.04,
                        Number(cat.total_amount) / maxCategoryAmount
                      );
                      const isTop = idx === 0;
                      return (
                        <div
                          key={cat.category_id}
                          className="grid grid-cols-12 items-center gap-2 text-xs sm:gap-3"
                        >
                          <div className="col-span-5 truncate font-medium text-[#133446] sm:col-span-4">
                            {cat.category_name}
                          </div>
                          <div className="col-span-4 h-3.5 overflow-hidden rounded bg-slate-100 sm:col-span-5">
                            <motion.div
                              initial={{ scaleX: 0 }}
                              animate={{ scaleX: ratio }}
                              transition={{ ...SPRING_PHYSICS, delay: 0.08 + idx * 0.05 }}
                              style={{ transformOrigin: "left" }}
                              className={`h-full w-full rounded ${
                                isTop ? "bg-[#133446]" : "bg-[#0d7c66]"
                              }`}
                            />
                          </div>
                          <div className="font-mono-num col-span-3 text-right font-semibold text-[#133446]">
                            {formatRupiah(cat.total_amount)}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>

            {/* Right Sage-Teal Highlight Panel */}
            <div className="flex flex-col justify-between border-t border-slate-200/80 bg-[#edf4f2] p-4 sm:p-6 lg:col-span-5 lg:border-l lg:border-t-0">
              <div className="space-y-4">
                <div>
                  <p className="text-xs font-semibold text-slate-600">Kategori Pengeluaran Terbesar</p>
                  <div className="mt-1 flex items-baseline justify-between gap-2">
                    <h2 className="text-xl font-bold tracking-tight text-[#133446] sm:text-2xl">
                      {topCategory ? topCategory.category_name : "Belum Ada Data"}
                    </h2>
                    <span className="font-mono-num text-lg font-bold text-[#0d7c66] sm:text-xl">
                      {topCategory ? `${topPct}%` : "0%"}
                    </span>
                  </div>
                  <p className="mt-0.5 text-xs text-slate-600">
                    {topCategory
                      ? `${topCategory.transaction_count} transaksi tercatat sebesar ${formatRupiah(
                          topCategory.total_amount
                        )}`
                      : "Unggah struk belanja pertama Anda untuk melihat analisis otomatis."}
                  </p>
                </div>

                {/* Proportional Split Bar */}
                <div className="space-y-2.5 border-y border-slate-300/60 py-3.5 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-slate-600">Proporsi Pengeluaran</span>
                    <div className="flex items-center gap-3 text-[11px] font-medium text-slate-600">
                      <span className="inline-flex items-center gap-1">
                        <span className="h-2 w-2 rounded-xs bg-[#133446]" />
                        Terbesar
                      </span>
                      <span className="inline-flex items-center gap-1">
                        <span className="h-2 w-2 rounded-xs bg-[#cbd5e1]" />
                        Lainnya
                      </span>
                    </div>
                  </div>

                  <div className="flex justify-between font-mono-num font-semibold text-[#133446]">
                    <span>
                      {topCategory ? `${topCategory.category_name}: ${formatRupiah(topAmount)}` : "-"}
                    </span>
                    <span className="text-slate-600">{otherPct}% lainnya</span>
                  </div>

                  <div className="flex h-3 w-full overflow-hidden rounded-md bg-slate-200">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${topPct}%` }}
                      transition={SPRING_PHYSICS}
                      className="h-full bg-[#133446]"
                    />
                    <div style={{ width: `${otherPct}%` }} className="h-full bg-[#b7cbc6]" />
                  </div>
                </div>

                <p className="text-xs leading-relaxed text-slate-600">
                  {topCategory
                    ? `Kategori ${topCategory.category_name} menyumbang ${topPct}% dari total pengeluaran pada periode ini, sedangkan kategori lainnya sebesar ${formatRupiah(
                        otherAmount
                      )}.`
                    : "Seluruh angka dihitung secara deterministik oleh backend dari item struk yang telah Anda konfirmasi."}
                </p>
              </div>

              <div className="mt-5 flex flex-wrap items-center gap-2.5">
                <MagneticButton>
                  <Link
                    href="/receipts/upload"
                    className="inline-flex items-center gap-2 rounded-xl bg-[#0d7c66] px-4 py-2.5 text-xs font-semibold text-white shadow-sm transition hover:bg-[#0a6351] active:scale-[0.98]"
                  >
                    <ScanLine className="h-4 w-4" strokeWidth={2} />
                    <span>Scan Struk Baru</span>
                  </Link>
                </MagneticButton>
                <Link
                  href="/reports"
                  className="rounded-xl border border-slate-300/80 bg-white px-4 py-2.5 text-xs font-semibold text-[#133446] transition hover:bg-slate-50"
                >
                  Laporan Periode
                </Link>
              </div>
            </div>
          </motion.section>

          {/* Bottom Detail Table Section */}
          <section className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-bold tracking-tight text-[#133446]">
                Transaksi Terbaru
              </h2>
              <Link
                href="/transactions"
                className="text-xs font-semibold text-[#0d7c66] hover:underline"
              >
                Lihat & kelola semua transaksi
              </Link>
            </div>

            {recent.length === 0 ? (
              <BentoSurface className="flex flex-col items-center justify-center py-8 text-center">
                <p className="text-sm text-slate-500">
                  Belum ada transaksi pada periode ini.
                </p>
                <Link
                  href="/receipts/upload"
                  className="mt-3 inline-flex items-center gap-1.5 rounded-xl bg-[#0d7c66] px-4 py-2 text-xs font-semibold text-white"
                >
                  <Plus className="h-3.5 w-3.5" />
                  <span>Upload Struk</span>
                </Link>
              </BentoSurface>
            ) : (
              <div className="overflow-hidden rounded-2xl border border-slate-200/90 bg-white shadow-[0_6px_20px_-12px_rgba(19,52,70,0.08)]">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="border-b border-slate-200/80 bg-[#f9fbfb] text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                      <tr>
                        <th className="px-4 py-3">Toko / Merchant</th>
                        <th className="px-4 py-3">Tanggal</th>
                        <th className="hidden px-4 py-3 sm:table-cell">Kategori</th>
                        <th className="hidden px-4 py-3 text-right md:table-cell">Item</th>
                        <th className="px-4 py-3 text-right">Total</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      <AnimatePresence>
                        {recent.map((tx) => (
                          <tr key={tx.id} className="transition hover:bg-[#f4f7f6]/70">
                            <td className="px-4 py-3">
                              <Link
                                href={`/transactions/${tx.id}`}
                                className="font-semibold text-[#133446] hover:text-[#0d7c66] hover:underline"
                              >
                                {tx.store_name}
                              </Link>
                              <p className="text-[11px] text-slate-500 sm:hidden">
                                {tx.category_name || "Lainnya"}
                              </p>
                            </td>
                            <td className="font-mono-num px-4 py-3 text-xs text-slate-600">
                              {tx.transaction_date}
                            </td>
                            <td className="hidden px-4 py-3 sm:table-cell">
                              <span className="rounded-md bg-[#edf4f2] px-2 py-0.5 text-xs font-medium text-[#133446]">
                                {tx.category_name || "Lainnya"}
                              </span>
                            </td>
                            <td className="font-mono-num hidden px-4 py-3 text-right text-xs text-slate-500 md:table-cell">
                              {tx.items?.length || 1}
                            </td>
                            <td className="font-mono-num px-4 py-3 text-right font-bold text-[#133446]">
                              {formatRupiah(tx.total_amount)}
                            </td>
                          </tr>
                        ))}
                      </AnimatePresence>
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
