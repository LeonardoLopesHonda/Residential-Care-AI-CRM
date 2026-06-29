import type { Metadata } from "next";
import Link from "next/link";
import Footer from "@/components/Footer";
import "./globals.css";

export const metadata: Metadata = {
  title: "Residential Care CRM AI Layer",
  description: "AI workflow layer for elderly residential care facilities",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="flex min-h-screen flex-col">
        <header className="border-b border-slate-200/80 bg-white/90 backdrop-blur-sm">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
            <Link href="/" className="text-lg font-semibold text-brand-700">
              Residential Care CRM AI
            </Link>
            <nav className="flex gap-4 text-sm">
              <Link href="/intake" className="text-slate-600 hover:text-brand-600">
                Intake
              </Link>
              <Link href="/incidents" className="text-slate-600 hover:text-brand-600">
                Incidents
              </Link>
              <Link href="/audit" className="text-slate-600 hover:text-brand-600">
                Audit Trail
              </Link>
              <Link href="/demos" className="text-slate-600 hover:text-brand-600">
                Demos
              </Link>
            </nav>
          </div>
        </header>
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
