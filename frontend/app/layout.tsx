import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import Navbar from "@/components/Navbar";

const geistSans = Geist({
  subsets: ["latin"],
  variable: "--font-geist",
});

const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});

export const metadata: Metadata = {
  title: "StrukIn — Foto Struk, Jadi Laporan Keuangan",
  description: "Aplikasi pencatatan dan monitoring pengeluaran otomatis berbasis OCR dan AI",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id" className={`${geistSans.variable} ${geistMono.variable}`}>
      <body className="min-h-[100dvh] bg-[#f9fafb] text-zinc-900">
        <Navbar />
        <main className="mx-auto max-w-7xl px-4 py-5 sm:px-6">{children}</main>
      </body>
    </html>
  );
}
