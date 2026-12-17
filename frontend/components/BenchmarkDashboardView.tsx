import { formatRupiah } from "@/services/api";

export interface PublicOverviewData {
  total_expense: string;
  transaction_count: number;
  average_expense: string;
  category_count: number;
  categories: Array<{
    category_name: string;
    transaction_count: number;
    total_amount: string;
  }>;
}

export default function BenchmarkDashboardView({
  mode,
  data,
}: {
  mode: "CSR" | "SSR";
  data: PublicOverviewData;
}) {
  const totalNum = Number(data.total_expense || 0);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-zinc-900">
            Dashboard Perbandingan ({mode})
          </h1>
          <p className="text-sm text-zinc-500">
            {mode === "CSR"
              ? "Dirender di browser (Client-Side Rendering) setelah fetch API selesai."
              : "Dirender di server (Server-Side Rendering) sebelum HTML dikirim ke browser."}
          </p>
        </div>
        <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800">
          Mode: {mode}
        </span>
      </div>

      {/* Asymmetric Bento 7/5 Split */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="flex flex-col justify-between rounded-3xl border border-slate-200/70 bg-white p-5 shadow-[0_16px_32px_-16px_rgba(0,0,0,0.06)] lg:col-span-7">
          <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
            Total Pengeluaran
          </p>
          <p className="font-mono-num mt-3 text-3xl font-bold tracking-tight text-zinc-900 sm:text-4xl">
            {formatRupiah(data.total_expense)}
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4 lg:col-span-5">
          <div className="rounded-3xl border border-slate-200/70 bg-white p-5 shadow-[0_16px_32px_-16px_rgba(0,0,0,0.06)]">
            <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
              Jumlah Transaksi
            </p>
            <p className="font-mono-num mt-2 text-2xl font-bold text-zinc-900">
              {data.transaction_count}
            </p>
          </div>
          <div className="rounded-3xl border border-slate-200/70 bg-white p-5 shadow-[0_16px_32px_-16px_rgba(0,0,0,0.06)]">
            <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
              Rata-Rata Transaksi
            </p>
            <p className="font-mono-num mt-2 text-xl font-bold text-zinc-900">
              {formatRupiah(data.average_expense)}
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-slate-200/70 bg-white p-5 shadow-[0_16px_32px_-16px_rgba(0,0,0,0.06)]">
        <h2 className="text-base font-semibold text-zinc-900">
          Ringkasan Kategori ({data.category_count} kategori)
        </h2>
        <ul className="mt-3 divide-y divide-slate-100 text-sm">
          {data.categories.map((cat) => {
            const pct =
              totalNum > 0
                ? Math.min(100, Math.round((Number(cat.total_amount) / totalNum) * 100))
                : 0;
            return (
              <li key={cat.category_name} className="space-y-1.5 py-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-zinc-700">
                    {cat.category_name} ({cat.transaction_count}x)
                  </span>
                  <span className="font-mono-num font-semibold text-zinc-900">
                    {formatRupiah(cat.total_amount)}
                  </span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                  <div
                    style={{ width: `${pct}%` }}
                    className="h-full rounded-full bg-emerald-600"
                  />
                </div>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
