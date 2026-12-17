"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  Activity,
  BarChart3,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Receipt,
  ScanLine,
  X,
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
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    setHasToken(Boolean(getToken()));
    setMobileOpen(false);
  }, [pathname]);

  function handleLogout() {
    clearToken();
    setHasToken(false);
    router.push("/login");
  }

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-[#f4f7f6]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-3 py-2.5 sm:px-6">
        <Link href="/dashboard" className="flex items-center gap-2 tracking-tight">
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#133446] text-white">
            <ScanLine className="h-3.5 w-3.5" strokeWidth={2.2} />
          </span>
          <span className="text-base font-bold text-[#133446]">StrukIn</span>
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden items-center gap-1 text-sm md:flex">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                  active ? "text-white" : "text-slate-600 hover:text-[#133446]"
                }`}
              >
                {active && (
                  <motion.span
                    layoutId="activeNavPill"
                    transition={SPRING_PHYSICS}
                    className="absolute inset-0 -z-10 rounded-lg bg-[#133446]"
                  />
                )}
                {Icon && <Icon className="h-3.5 w-3.5" strokeWidth={1.9} />}
                <span>{item.label}</span>
              </Link>
            );
          })}

          {hasToken ? (
            <button
              onClick={handleLogout}
              className="ml-2 flex items-center gap-1.5 rounded-lg border border-slate-300/80 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 active:scale-[0.98]"
            >
              <LogOut className="h-3.5 w-3.5" strokeWidth={1.9} />
              <span>Keluar</span>
            </button>
          ) : (
            <Link
              href="/login"
              className="ml-2 flex items-center gap-1.5 rounded-lg bg-[#0d7c66] px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-[#0a6351] active:scale-[0.98]"
            >
              <LogIn className="h-3.5 w-3.5" strokeWidth={1.9} />
              <span>Masuk</span>
            </Link>
          )}
        </nav>

        {/* Mobile Menu Button */}
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          aria-label="Toggle navigasi"
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-[#133446] md:hidden"
        >
          {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
        </button>
      </div>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-t border-slate-200/80 bg-white md:hidden"
          >
            <div className="flex flex-col gap-1 px-3 py-3">
              {NAV_ITEMS.map((item) => {
                const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold ${
                      active ? "bg-[#133446] text-white" : "text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    {Icon && <Icon className="h-4 w-4" strokeWidth={1.9} />}
                    <span>{item.label}</span>
                  </Link>
                );
              })}

              {hasToken ? (
                <button
                  onClick={handleLogout}
                  className="mt-1 flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-700"
                >
                  <LogOut className="h-4 w-4" />
                  <span>Keluar</span>
                </button>
              ) : (
                <Link
                  href="/login"
                  className="mt-1 flex items-center gap-2 rounded-lg bg-[#0d7c66] px-3 py-2 text-sm font-semibold text-white"
                >
                  <LogIn className="h-4 w-4" />
                  <span>Masuk</span>
                </Link>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
