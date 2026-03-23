"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ReactNode } from "react";

import { logout } from "@/services/auth";
import { Button, Card, PageContainer } from "@/components/ui";

const LINKS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/appointments", label: "Termine" },
  { href: "/imports", label: "Importe" },
  { href: "/waitlist", label: "Warteliste" },
  { href: "/settings", label: "Einstellungen" },
];

export function AdminShell({ title, children }: { title: string; children: ReactNode }) {
  const pathname = usePathname();

  const handleLogout = async () => {
    await logout();
    window.location.href = "/login";
  };

  return (
    <PageContainer className="space-y-5">
      <Card className="fs-fade-up p-4 md:p-5">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <h1 className="text-2xl font-semibold text-slate-900 md:text-3xl" data-testid="page-title">{title}</h1>
          <Button onClick={() => void handleLogout()} size="sm" variant="secondary">
            Abmelden
          </Button>
        </div>
        <nav className="mt-4 flex flex-wrap gap-2">
          {LINKS.map((link) => {
            const active = pathname === link.href;
            return (
              <Link
                key={link.href}
                className={
                  active
                    ? "rounded-xl border border-cyan-300 bg-cyan-50 px-3 py-1.5 text-sm font-semibold text-cyan-900"
                    : "rounded-xl border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:bg-slate-50"
                }
                data-testid={`nav-${link.href.replace("/", "") || "home"}`}
                href={link.href}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>
      </Card>
      <Card className="fs-fade-up fs-fade-delay-1 p-4 md:p-5">{children}</Card>
    </PageContainer>
  );
}
