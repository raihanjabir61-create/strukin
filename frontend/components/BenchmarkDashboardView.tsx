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
  const maxCat = Math.max(...data.categories.map((c) => Number(c.total_amount)), 1);
  const topCat = [...data.categories].sort(
    (a, b) => Number(b.total_amount) - Number(a.total_amount)
  )[0];
  const topPct =
    totalNum > 0 && topCat ? Math.round((Number(topCat.total_amount) / totalNum) * 100) : 0;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#133446]">
            Dashboard Perbandingan ({mode})
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            {mode === "CSR"
              ? "Dirender di browser (Client-Side Rendering) setelah fetch API selesai."
              : "Dirender di server (Server-Side Rendering) sebelum HTML dikirim ke browser."}
          </p>
        </div>
        <span className="rounded-lg bg-[#133446] px-3 py-1 text-xs font-semibold text-white">
          Mode: {mode}
        </span>
      </div>

      {/* Unified Split Analytical Panel */}
      <div className="grid grid-cols-1 overflow-hidden rounded-2xl border border-slate-200/90 bg-white shadow-[0_10px_30px_-15px_rgba(19,52,70,0.1)] lg:grid-cols-12">
        <div className="p-4 sm:p-6 lg:col-span-7">
          <div className="grid grid-cols-2 gap-4 border-b border-slate-200/80 pb-4 sm:grid-cols-3">
            <div className="col-span-2 sm:col-span-1">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                Total Pengeluaran
              </p>
              <p className="font-mono-num mt-1 text-2xl font-bold text-[#133446]">
                {formatRupiah(data.total_expense)}
              </p>
            </div>
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                Transaksi
              </p>
              <p className="font-mono-num mt-1 text-2xl font-bold text-[#133446]">
                {data.transaction_count}
              </p>
            </div>
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                Rata-Rata
              </p>
              <p className="font-mono-num mt-1 text-lg font-bold text-[#133446]">
                {formatRupiah(data.average_expense)}
              </p>
            </div>
          </div>

          <div className="pt-4">
            <h2 className="mb-3 text-sm font-bold text-[#133446]">
              Ringkasan Kategori ({data.category_count} kategori)
            </h2>
            <ul className="space-y-2.5 text-xs">
              {data.categories.map((cat, idx) => {
                const widthPct = Math.max(4, Math.round((Number(cat.total_amount) / maxCat) * 100));
                return (
                  <li key={cat.category_name} className="grid grid-cols-12 items-center gap-2">
                    <span className="col-span-5 truncate font-medium text-[#133446] sm:col-span-4">
                      {cat.category_name} ({cat.transaction_count}x)
                    </span>
                    <div className="col-span-4 h-3 overflow-hidden rounded bg-slate-100 sm:col-span-5">
                      <div
                        style={{ width: `${widthPct}%` }}
                        className={`h-full rounded ${
                          idx === 0 ? "bg-[#133446]" : "bg-[#0d7c66]"
                        }`}
                      />
                    </div>
                    <span className="font-mono-num col-span-3 text-right font-semibold text-[#133446]">
                      {formatRupiah(cat.total_amount)}
                    </span>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>

        <div className="flex flex-col justify-between border-t border-slate-200/80 bg-[#edf4f2] p-4 sm:p-6 lg:col-span-5 lg:border-l lg:border-t-0">
          <div className="space-y-3">
            <p className="text-xs font-semibold text-slate-600">Sorotan Kategori Terbesar</p>
            <div className="flex items-baseline justify-between gap-2">
              <p className="text-xl font-bold text-[#133446]">
                {topCat ? topCat.category_name : "-"}
              </p>
              <span className="font-mono-num text-lg font-bold text-[#0d7c66]">{topPct}%</span>
            </div>
            <div className="flex h-2.5 w-full overflow-hidden rounded-md bg-slate-200">
              <div style={{ width: `${topPct}%` }} className="h-full bg-[#133446]" />
              <div style={{ width: `${100 - topPct}%` }} className="h-full bg-[#b7cbc6]" />
            </div>
            <p className="text-xs leading-relaxed text-slate-600">
              Halaman ini menyajikan data agregat yang identik antara mode Client-Side Rendering
              (/csr) dan Server-Side Rendering (/ssr) untuk pengujian Lighthouse Fast 3G.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
