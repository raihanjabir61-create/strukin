"use client";

import { useEffect, useState } from "react";
import BenchmarkDashboardView, {
  type PublicOverviewData,
} from "@/components/BenchmarkDashboardView";
import { API_URL } from "@/services/api";

export default function CSRPage() {
  const [data, setData] = useState<PublicOverviewData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const res = await fetch(`${API_URL}/api/dashboard/public-overview`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const json = (await res.json()) as PublicOverviewData;
        if (active) setData(json);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Gagal memuat data CSR.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="rounded-3xl border border-slate-200/70 bg-white p-5 text-sm font-medium text-zinc-600">
          Memuat data dashboard via Client-Side Rendering (CSR)...
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-700" role="alert">
        Gagal mengambil data CSR dari backend API: {error || "Data kosong"}
      </div>
    );
  }

  return <BenchmarkDashboardView mode="CSR" data={data} />;
}
