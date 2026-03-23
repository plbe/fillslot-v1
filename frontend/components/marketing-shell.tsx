"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ReactNode } from "react";

import { GITHUB_REPO_URL, SHOWCASE_MODE } from "@/lib/mode";
import { CONTACT_EMAIL, DEMO_EXTERNAL, DEMO_HREF, MARKETING_NAV_ITEMS, SITE_NAME } from "@/lib/site";

function navClass(pathname: string, href: string): string {
  const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
  return active
    ? "rounded-full border border-cyan-300 bg-cyan-50 px-3 py-1.5 text-cyan-900"
    : "rounded-full px-3 py-1.5 text-slate-700 transition hover:bg-white hover:text-slate-900";
}

function DemoButton({
  className,
  label = "Demo anfragen",
  testId,
}: {
  className?: string;
  label?: string;
  testId?: string;
}) {
  const baseClass =
    "inline-flex items-center justify-center rounded-full border border-cyan-600 bg-cyan-600 px-5 py-2.5 text-sm font-semibold text-white shadow-[0_12px_30px_rgba(14,116,144,0.25)] transition hover:-translate-y-0.5 hover:bg-cyan-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-2";
  const composedClass = className ? `${baseClass} ${className}` : baseClass;

  if (DEMO_EXTERNAL) {
    return (
      <a className={composedClass} data-testid={testId} href={DEMO_HREF} rel="noreferrer" target="_blank">
        {label}
      </a>
    );
  }

  return (
    <a className={composedClass} data-testid={testId} href={DEMO_HREF}>
      {label}
    </a>
  );
}

export function MarketingShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen fs-grid-bg">
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/75 backdrop-blur-xl">
        <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-3 px-6 py-4">
          <Link className="inline-flex items-center gap-2 text-sm font-semibold tracking-wide text-slate-900" href="/">
            <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-slate-900 text-xs text-cyan-200">FS</span>
            {SITE_NAME}
          </Link>
          <nav className="hidden items-center gap-1 text-sm font-medium md:flex">
            {MARKETING_NAV_ITEMS.map((item) => (
              <Link className={navClass(pathname, item.href)} href={item.href} key={item.href}>
                {item.label}
              </Link>
            ))}
          </nav>
          <div className="flex items-center gap-2">
            {SHOWCASE_MODE ? (
              <a
                className="rounded-full border border-slate-300 bg-white/80 px-4 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
                href={GITHUB_REPO_URL}
                rel="noreferrer"
                target="_blank"
              >
                GitHub
              </a>
            ) : null}
            <Link
              className="rounded-full border border-slate-300 bg-white/80 px-4 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
              href="/login"
            >
              Login
            </Link>
            <DemoButton className="hidden md:inline-flex" />
          </div>
          <nav className="flex w-full flex-wrap items-center gap-2 pt-1 text-xs font-medium text-slate-600 md:hidden">
            {MARKETING_NAV_ITEMS.map((item) => (
              <Link
                className={navClass(pathname, item.href)}
                href={item.href}
                key={item.href}
              >
                {item.label}
              </Link>
            ))}
            <DemoButton className="px-3 py-1.5 text-xs" />
          </nav>
        </div>
      </header>

      <div className="relative overflow-hidden">
        <div className="pointer-events-none absolute -top-20 right-0 h-80 w-80 rounded-full bg-cyan-300/25 blur-3xl" />
        <div className="pointer-events-none absolute left-0 top-72 h-72 w-72 rounded-full bg-orange-300/20 blur-3xl" />
        {children}
      </div>

      <footer className="border-t border-slate-200 bg-white/80 backdrop-blur">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-6 py-8 text-sm text-slate-600 md:flex-row md:items-center md:justify-between">
          <p className="max-w-xl">
            {SITE_NAME} - Terminlücken intelligent nachbesetzen. Kontakt:{" "}
            <a className="font-medium text-slate-900 underline-offset-2 hover:underline" href={`mailto:${CONTACT_EMAIL}`}>
              {CONTACT_EMAIL}
            </a>
          </p>
          <div className="flex flex-wrap items-center gap-4 text-slate-700">
            <Link className="hover:text-slate-900" href="/funktionen">
              Funktionen
            </Link>
            <Link className="hover:text-slate-900" href="/preise">
              Preise
            </Link>
            <Link className="hover:text-slate-900" href="/kontakt">
              Kontakt
            </Link>
            <Link className="hover:text-slate-900" href="/impressum">
              Impressum
            </Link>
            <Link className="hover:text-slate-900" href="/datenschutz">
              Datenschutz
            </Link>
            {SHOWCASE_MODE ? (
              <a className="hover:text-slate-900" href={GITHUB_REPO_URL} rel="noreferrer" target="_blank">
                Open-Source
              </a>
            ) : null}
          </div>
        </div>
      </footer>
    </div>
  );
}

export { DemoButton };
