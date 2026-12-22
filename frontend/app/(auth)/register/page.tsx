"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ScanLine } from "lucide-react";
import { api, setToken } from "@/services/api";
import { BentoSurface, MagneticButton, SkeletonBlock } from "@/components/MotionPrimitives";

export default function RegisterPage() {
  const router = useRouter();
  const [mounted, setMounted] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.register({ name, email, password });
      setToken(res.access_token);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registrasi gagal.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid min-h-[68dvh] grid-cols-1 items-center gap-6 lg:grid-cols-12">
      <div className="space-y-3 lg:col-span-6">
        <div className="inline-flex h-10 w-10 items-center justify-center rounded-2xl bg-[#133446] text-white">
          <ScanLine className="h-5 w-5" strokeWidth={2} />
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-[#133446]">Buat Akun StrukIn</h1>
        <p className="text-sm leading-relaxed text-slate-600 max-w-[48ch]">
          Setiap akun memiliki ruang penyimpanan struk dan catatan transaksi yang terisolasi aman.
        </p>
      </div>

      <BentoSurface className="lg:col-span-6">
        {error && (
          <div
            className="mb-4 rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700"
            role="alert"
          >
            {error}
          </div>
        )}

        {!mounted ? (
          <SkeletonBlock className="h-72 w-full" />
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                Nama Lengkap
              </label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#0d7c66]"
                placeholder="Raka Pratama"
              />
            </div>
            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#0d7c66]"
                placeholder="raka@contoh.com"
              />
            </div>
            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                Password
              </label>
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#0d7c66]"
                placeholder="Minimal 6 karakter"
              />
            </div>
            <MagneticButton className="w-full pt-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-xl bg-[#0d7c66] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#0a6351] disabled:opacity-50 active:scale-[0.98]"
              >
                {loading ? "Mendaftarkan..." : "Daftar"}
              </button>
            </MagneticButton>
          </form>
        )}

        <p className="mt-5 text-center text-sm text-zinc-600">
          Sudah punya akun?{" "}
          <Link href="/login" className="font-semibold text-[#0d7c66] hover:underline">
            Masuk di sini
          </Link>
        </p>
      </BentoSurface>
    </div>
  );
}
