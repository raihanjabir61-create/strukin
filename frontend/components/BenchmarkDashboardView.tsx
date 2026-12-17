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
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Dashboard Perbandingan ({mode})
          </h1>
          <p className="text-sm text-slate-500">
            {mode === "CSR"
              ? "Dirender di browser (Client-Side Rendering) setelah fetch API selesai."
              : "Dirender di server (Server-Side Rendering) sebelum HTML dikirim ke browser."}
          </p>
        </div>
        <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
          Mode: {mode}
        </span>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Total Pengeluaran</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {formatRupiah(data.total_expense)}
          </p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Jumlah Transaksi</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">{data.transaction_count}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Rata-Rata Transaksi</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {formatRupiah(data.average_expense)}
          </p>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-base font-semibold text-slate-900">
          Ringkasan Kategori ({data.category_count} kategori)
        </h2>
        <ul className="mt-4 divide-y divide-slate-100 text-sm">
          {data.categories.map((cat) => (
            <li key={cat.category_name} className="flex items-center justify-between py-2">
              <span className="text-slate-700">
                {cat.category_name} ({cat.transaction_count}x)
              </span>
              <span className="font-semibold text-slate-900">
                {formatRupiah(cat.total_amount)}
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
