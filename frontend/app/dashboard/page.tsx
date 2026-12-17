"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowUpRight, Plus, Receipt, ScanLine, Wallet } from "lucide-react";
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

    async function load() {
      try {
        const [sumRes, catRes, txRes] = await Promise.all([
          api.getDashboardSummary(),
          api.getDashboardCategories(),
          api.getTransactions(),
        ]);
        setSummary(sumRes);
        setCategories(catRes);
        setRecent(txRes.slice(0, 6));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Gagal memuat dashboard.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const totalNum = Number(summary?.total_expense || 0);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-700">
            <LivePulseDot active={!error && !loading} />
            <span>Ringkasan Deterministik</span>
          </div>
          <h1 className="text-3xl font-bold tracking-tight text-zinc-900">
            Dashboard Pengeluaran
          </h1>
          <p className="text-sm text-zinc-500 max-w-[60ch]">
            Pantau total pengeluaran, distribusi kategori, dan riwayat transaksi dari hasil scan struk.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <MagneticButton>
            <Link
              href="/receipts/upload"
              className="inline-flex items-center gap-2 rounded-2xl bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-700 active:scale-[0.98]"
            >
              <ScanLine className="h-4 w-4" strokeWidth={2} />
              <span>Scan Struk Baru</span>
            </Link>
          </MagneticButton>
          <Link
            href="/transactions"
            className="inline-flex items-center gap-1.5 rounded-2xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-zinc-700 transition hover:bg-slate-50 active:scale-[0.98]"
          >
            <span>Kelola Transaksi</span>
            <ArrowUpRight className="h-4 w-4 text-zinc-400" strokeWidth={1.75} />
          </Link>
        </div>
      </div>

      {loading && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <SkeletonBlock className="h-44 lg:col-span-7" />
          <SkeletonBlock className="h-44 lg:col-span-5" />
          <SkeletonBlock className="h-72 lg:col-span-5" />
          <SkeletonBlock className="h-72 lg:col-span-7" />
        </div>
      )}

      {error && (
        <BentoSurface className="border-amber-200/80 bg-amber-50/70">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <p className="text-sm font-medium text-amber-900">{error}</p>
            <Link
              href="/login"
              className="rounded-xl bg-zinc-900 px-4 py-2 text-xs font-semibold text-white transition hover:bg-zinc-800 active:scale-[0.98]"
            >
              Masuk ke Akun
            </Link>
          </div>
        </BentoSurface>
      )}

      {summary && !loading && (
        <div className="space-y-4">
          {/* Baris 1: Asymmetric Bento 7/5 Split */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            <BentoSurface className="flex flex-col justify-between lg:col-span-7" delay={0.04}>
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-zinc-500">
                  <Wallet className="h-4 w-4 text-emerald-600" strokeWidth={1.75} />
                  Total Pengeluaran Tercatat
                </span>
                <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Semua Periode
                </span>
              </div>
              <div className="mt-6">
                <p className="font-mono-num text-4xl font-bold tracking-tight text-zinc-900 sm:text-5xl">
                  {formatRupiah(summary.total_expense)}
                </p>
                <p className="mt-2 text-xs text-zinc-500">
                  Dihitung langsung oleh backend PostgreSQL dari seluruh item transaksi terkonfirmasi.
                </p>
              </div>
            </BentoSurface>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:col-span-5 lg:grid-cols-1">
              <BentoSurface className="flex items-center justify-between p-6" delay={0.08}>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                    Jumlah Transaksi
                  </p>
                  <p className="font-mono-num mt-1 text-3xl font-bold text-zinc-900">
                    {summary.transaction_count}
                  </p>
                </div>
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100 text-zinc-700">
                  <Receipt className="h-5 w-5" strokeWidth={1.75} />
                </div>
              </BentoSurface>

              <BentoSurface className="flex items-center justify-between p-6" delay={0.12}>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
                    Rata-Rata per Transaksi
                  </p>
                  <p className="font-mono-num mt-1 text-2xl font-bold text-zinc-900">
                    {formatRupiah(summary.average_expense)}
                  </p>
                </div>
                <Link
                  href="/reports"
                  className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-zinc-700 transition hover:bg-slate-50"
                >
                  Lihat Laporan
                </Link>
              </BentoSurface>
            </div>
          </div>

          {/* Baris 2: Asymmetric Bento 5/7 Split */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            <BentoSurface className="lg:col-span-5" delay={0.16}>
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold tracking-tight text-zinc-900">
                  Distribusi Kategori
                </h2>
                <span className="text-xs text-zinc-400">{categories.length} aktif</span>
              </div>

              {categories.length === 0 ? (
                <div className="mt-6 rounded-2xl border border-dashed border-slate-200 p-6 text-center">
                  <p className="text-sm text-zinc-500">Belum ada pengeluaran tercatat.</p>
                </div>
              ) : (
                <ul className="mt-5 space-y-4">
                  {categories.map((cat, idx) => {
                    const pct =
                      totalNum > 0
                        ? Math.min(100, Math.round((Number(cat.total_amount) / totalNum) * 100))
                        : 0;
                    return (
                      <li key={cat.category_id} className="space-y-1.5">
                        <div className="flex items-center justify-between text-sm">
                          <span className="font-medium text-zinc-700">
                            {cat.category_name}{" "}
                            <span className="text-xs text-zinc-400">({cat.transaction_count}x)</span>
                          </span>
                          <span className="font-mono-num font-semibold text-zinc-900">
                            {formatRupiah(cat.total_amount)}
                          </span>
                        </div>
                        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                          <motion.div
                            initial={{ scaleX: 0 }}
                            animate={{ scaleX: pct / 100 }}
                            transition={{ ...SPRING_PHYSICS, delay: 0.2 + idx * 0.05 }}
                            style={{ transformOrigin: "left" }}
                            className="h-full w-full rounded-full bg-emerald-600"
                          />
                        </div>
                      </li>
                    );
                  })}
                </ul>
              )}
            </BentoSurface>

            <BentoSurface className="lg:col-span-7" delay={0.2}>
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold tracking-tight text-zinc-900">
                  Transaksi Terbaru
                </h2>
                <Link
                  href="/transactions"
                  className="text-xs font-semibold text-emerald-700 hover:underline"
                >
                  Semua transaksi
                </Link>
              </div>

              {recent.length === 0 ? (
                <div className="mt-6 flex flex-col items-center justify-center rounded-2xl border border-dashed border-slate-200 p-8 text-center">
                  <p className="text-sm text-zinc-500">
                    Belum ada transaksi. Mulai dengan memindai foto struk belanja Anda.
                  </p>
                  <Link
                    href="/receipts/upload"
                    className="mt-3 inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    <span>Upload Struk</span>
                  </Link>
                </div>
              ) : (
                <ul className="mt-4 divide-y divide-slate-100">
                  <AnimatePresence>
                    {recent.map((tx, idx) => (
                      <motion.li
                        key={tx.id}
                        layout
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ ...SPRING_PHYSICS, delay: 0.1 + idx * 0.04 }}
                        className="flex items-center justify-between py-3.5"
                      >
                        <div className="min-w-0 pr-4">
                          <Link
                            href={`/transactions/${tx.id}`}
                            className="block truncate text-sm font-semibold text-zinc-900 transition hover:text-emerald-700"
                          >
                            {tx.store_name}
                          </Link>
                          <p className="mt-0.5 text-xs text-zinc-500">
                            <span className="font-mono-num">{tx.transaction_date}</span> •{" "}
                            {tx.category_name || "Lainnya"}
                          </p>
                        </div>
                        <span className="font-mono-num shrink-0 text-sm font-bold text-zinc-900">
                          {formatRupiah(tx.total_amount)}
                        </span>
                      </motion.li>
                    ))}
                  </AnimatePresence>
                </ul>
              )}
            </BentoSurface>
          </div>
        </div>
      )}
    </div>
  );
}
