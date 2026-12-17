"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  BarChart3,
  LayoutDashboard,
  LogIn,
  LogOut,
  Receipt,
  ScanLine,
} from "lucide-react";
import { clearToken, getToken } from "@/services/api";
import { SPRING_PHYSICS } from "@/components/MotionPrimitives";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/receipts/upload", label: "Scan Struk", icon: ScanLine },
  { href: "/transactions", label: "Transaksi", icon: Receipt },
  { href: "/reports", label: "Laporan", icon: BarChart3 },
  { href: "/monitoring", label: "Monitoring", icon: Activity },
  { href: "/csr", label: "CSR", icon: null },
  { href: "/ssr", label: "SSR", icon: null },
];

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [hasToken, setHasToken] = useState(false);

  useEffect(() => {
    setHasToken(Boolean(getToken()));
  }, [pathname]);

  function handleLogout() {
    clearToken();
    setHasToken(false);
    router.push("/login");
  }

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <Link href="/dashboard" className="flex items-center gap-2.5 tracking-tight">
          <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-600 text-white shadow-sm">
            <ScanLine className="h-4 w-4" strokeWidth={2} />
          </span>
          <div className="flex flex-col">
            <span className="text-base font-bold leading-none text-zinc-900">StrukIn</span>
            <span className="hidden text-[11px] font-medium text-zinc-500 sm:inline">
              Pencatatan Pengeluaran Otomatis
            </span>
          </div>
        </Link>

        <nav className="flex flex-wrap items-center gap-1 text-sm">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative flex items-center gap-1.5 rounded-xl px-3 py-1.5 font-medium transition-colors ${
                  active ? "text-emerald-800" : "text-zinc-600 hover:text-zinc-900"
                }`}
              >
                {active && (
                  <motion.span
                    layoutId="activeNavPill"
                    transition={SPRING_PHYSICS}
                    className="absolute inset-0 -z-10 rounded-xl bg-emerald-50 border border-emerald-200/60"
                  />
                )}
                {Icon && <Icon className="h-3.5 w-3.5" strokeWidth={1.75} />}
                <span>{item.label}</span>
              </Link>
            );
          })}

          {hasToken ? (
            <button
              onClick={handleLogout}
              className="ml-2 flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-zinc-700 transition hover:bg-slate-50 active:scale-[0.98]"
            >
              <LogOut className="h-3.5 w-3.5" strokeWidth={1.75} />
              <span>Keluar</span>
            </button>
          ) : (
            <Link
              href="/login"
              className="ml-2 flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-emerald-700 active:scale-[0.98]"
            >
              <LogIn className="h-3.5 w-3.5" strokeWidth={1.75} />
              <span>Masuk</span>
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
