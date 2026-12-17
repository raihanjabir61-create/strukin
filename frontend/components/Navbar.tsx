"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken, getToken } from "@/services/api";
import { useEffect, useState } from "react";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/receipts/upload", label: "Scan Struk" },
  { href: "/transactions", label: "Transaksi" },
  { href: "/reports", label: "Laporan" },
  { href: "/monitoring", label: "Monitoring WS" },
  { href: "/csr", label: "CSR" },
  { href: "/ssr", label: "SSR" },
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
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <Link href="/dashboard" className="flex items-center gap-2 font-bold text-slate-900">
          <span className="rounded bg-emerald-600 px-2 py-0.5 text-sm text-white">StrukIn</span>
          <span className="text-sm font-normal text-slate-500 hidden sm:inline">
            Foto Struk, Jadi Laporan Keuangan
          </span>
        </Link>

        <nav className="flex flex-wrap items-center gap-2 text-sm">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`rounded-md px-2.5 py-1.5 transition ${
                  active
                    ? "bg-emerald-50 font-semibold text-emerald-700"
                    : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                {item.label}
              </Link>
            );
          })}

          {hasToken ? (
            <button
              onClick={handleLogout}
              className="ml-2 rounded-md border border-slate-300 px-3 py-1.5 text-slate-700 hover:bg-slate-100"
            >
              Keluar
            </button>
          ) : (
            <Link
              href="/login"
              className="ml-2 rounded-md bg-emerald-600 px-3 py-1.5 font-medium text-white hover:bg-emerald-700"
            >
              Masuk
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
