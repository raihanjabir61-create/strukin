"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { motion } from "framer-motion";
import { CheckCircle2, FileImage, ScanLine, UploadCloud } from "lucide-react";
import { api } from "@/services/api";
import { BentoSurface, MagneticButton, SPRING_PHYSICS } from "@/components/MotionPrimitives";

export default function UploadReceiptPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) {
      setError("Pilih foto struk (.jpg, .jpeg, .png) terlebih dahulu.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await api.uploadReceipt(file);
      router.push(`/receipts/${res.receipt_id}/review`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal mengunggah struk.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-12">
      <div className="space-y-4 lg:col-span-5">
        <span className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-[#edf4f2] px-3 py-1 text-xs font-semibold text-[#133446]">
          <ScanLine className="h-3.5 w-3.5 text-[#0d7c66]" strokeWidth={2} />
          Pipeline OCR + AI Evaluator
        </span>
        <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
          Upload & Pindai Foto Struk
        </h1>
        <p className="text-sm leading-relaxed text-zinc-600 max-w-[55ch]">
          Sistem meluruskan perspektif kertas struk secara otomatis, membaca daftar barang dan harga,
          lalu menyiapkan formulir koreksi sebelum data disimpan ke database.
        </p>

        <ul className="space-y-2.5 pt-2 text-sm text-zinc-600">
          <li className="flex items-center gap-2.5">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" strokeWidth={2} />
            <span>Mendukung format JPG, JPEG, dan PNG (maks. 5 MB)</span>
          </li>
          <li className="flex items-center gap-2.5">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" strokeWidth={2} />
            <span>Deteksi otomatis item, kuantitas, diskon, dan total struk</span>
          </li>
          <li className="flex items-center gap-2.5">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" strokeWidth={2} />
            <span>Kontrol penuh untuk memeriksa & mengoreksi sebelum simpan</span>
          </li>
        </ul>
      </div>

      <BentoSurface className="lg:col-span-7" delay={0.06}>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={SPRING_PHYSICS}
            className="mb-5 rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700"
            role="alert"
          >
            {error}
          </motion.div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5">
          <label className="group flex cursor-pointer flex-col items-center justify-center rounded-3xl border-2 border-dashed border-slate-300 bg-slate-50/60 p-10 text-center transition hover:border-emerald-500 hover:bg-emerald-50/30">
            <motion.div
              whileHover={{ scale: 1.06 }}
              transition={SPRING_PHYSICS}
              className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-white text-emerald-600 shadow-sm border border-slate-200/70"
            >
              <UploadCloud className="h-6 w-6" strokeWidth={1.75} />
            </motion.div>
            <span className="text-sm font-semibold text-zinc-800">
              Klik untuk memilih foto struk belanja
            </span>
            <span className="mt-1 text-xs text-zinc-500">
              Pastikan seluruh bagian kertas struk terlihat jelas di dalam foto
            </span>
            <input
              type="file"
              accept=".jpg,.jpeg,.png,image/jpeg,image/png"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="sr-only"
            />
          </label>

          {file && (
            <motion.div
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={SPRING_PHYSICS}
              className="flex items-center justify-between rounded-2xl border border-emerald-200 bg-emerald-50/70 px-4 py-3 text-sm"
            >
              <div className="flex items-center gap-2.5 text-emerald-900">
                <FileImage className="h-4 w-4 shrink-0 text-emerald-700" strokeWidth={1.75} />
                <span className="font-medium truncate max-w-[260px]">{file.name}</span>
              </div>
              <span className="font-mono-num text-xs font-semibold text-emerald-700">
                {Math.round(file.size / 1024)} KB
              </span>
            </motion.div>
          )}

          <div className="flex justify-end">
            <MagneticButton className="w-full sm:w-auto">
              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-xl bg-[#0d7c66] px-6 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-[#0a6351] disabled:opacity-50 active:scale-[0.98]"
              >
                {loading ? "Memproses OCR & Ekstraksi..." : "Upload & Ekstraksi Struk"}
              </button>
            </MagneticButton>
          </div>
        </form>
      </BentoSurface>
    </div>
  );
}
