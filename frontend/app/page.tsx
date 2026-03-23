import type { Metadata } from "next";
import Link from "next/link";

import { DemoButton, MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer, SectionHeader } from "@/components/ui";
import { GITHUB_REPO_URL, SHOWCASE_MODE } from "@/lib/mode";
import { marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "FillSlot",
  description: "Automatisiere RSVPs und Nachbesetzungen, um freie Termine in der Praxis sofort wieder zu füllen.",
  path: "/",
});

const KPI_ITEMS = [
  { label: "Weniger Leerlauf", value: "bis zu 35 %" },
  { label: "Antwortzeit auf freie Slots", value: "< 10 Min." },
  { label: "Pilot-Onboarding", value: "1 Werktag" },
];

const FEATURE_PREVIEW = [
  {
    title: "No-Show-Nachbesetzung",
    text: "Freigewordene Termine werden automatisch an passende Wartelisten-Einträge ausgespielt.",
    href: "/funktionen",
  },
  {
    title: "Öffentliche RSVP-Flows",
    text: "Patientinnen und Patienten bestätigen oder sagen Termine selbstständig über sichere Token-Links ab.",
    href: "/funktionen",
  },
  {
    title: "Praxis-Dashboard",
    text: "Import, Auslastungsblick und Einstellungen in einem klaren Workflow für Teams.",
    href: "/preise",
  },
];

export default function HomePage() {
  return (
    <MarketingShell>
      <PageContainer className="space-y-16">
        <section className="grid gap-8 md:grid-cols-[1.05fr_0.95fr] md:items-center">
          <div className="fs-fade-up">
            <SectionHeader
              eyebrow={SHOWCASE_MODE ? "Oeffentliche Vorschau" : "Pilotbereit fuer Praxen"}
              subtitle="FillSlot verbindet Warteliste, öffentliche RSVP-Flows und asynchrone Offer-Generierung zu einem stabilen Ablauf für den Praxisalltag."
              title="Weniger Ausfälle. Mehr vergebene Termine."
              titleTestId="home-hero-title"
            />
            {SHOWCASE_MODE ? (
              <p className="mt-4 max-w-xl rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900 fs-fade-up fs-fade-delay-1">
                Diese Umgebung zeigt nur die oeffentliche Vorschau. Der produktive Praxisbetrieb laeuft getrennt.
              </p>
            ) : null}
            <div className="mt-8 flex flex-wrap gap-3 fs-fade-up fs-fade-delay-2">
              {SHOWCASE_MODE ? (
                <a
                  className="inline-flex items-center justify-center rounded-full border border-cyan-600 bg-cyan-600 px-5 py-2.5 text-sm font-semibold text-white shadow-[0_12px_30px_rgba(14,116,144,0.25)] transition hover:-translate-y-0.5 hover:bg-cyan-500"
                  data-testid="home-demo-link"
                  href={GITHUB_REPO_URL}
                  rel="noreferrer"
                  target="_blank"
                >
                  Auf GitHub ansehen
                </a>
              ) : (
                <DemoButton testId="home-demo-link" />
              )}
              <Link
                className="inline-flex items-center justify-center rounded-full border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-800 transition hover:border-slate-400 hover:bg-slate-50"
                href="/login"
              >
                {SHOWCASE_MODE ? "Zum Login-Hinweis" : "Zum Praxis-Login"}
              </Link>
            </div>
          </div>

          <Card className="fs-hero-glass fs-fade-up fs-fade-delay-3 p-6">
            <p className="text-sm font-semibold uppercase tracking-wide text-slate-600">Pilot-Metriken</p>
            <div className="mt-4 space-y-3">
              {KPI_ITEMS.map((item) => (
                <div className="rounded-2xl border border-slate-200 bg-white px-4 py-3" key={item.label}>
                  <p className="text-xs uppercase tracking-wide text-slate-500">{item.label}</p>
                  <p className="mt-1 text-2xl font-semibold text-slate-900">{item.value}</p>
                </div>
              ))}
            </div>
            <p className="mt-4 text-sm text-slate-600">
              Fokus für v1.0.0: stabile Workflows statt Feature-Bloat. Deploybar auf Vercel + Railway.
            </p>
          </Card>
        </section>

        <section className="fs-fade-up fs-fade-delay-1">
          <h2 className="text-3xl font-semibold text-slate-900">Was Praxen sofort bekommen</h2>
          <div className="mt-6 grid gap-4 md:grid-cols-3">
            {FEATURE_PREVIEW.map((feature) => (
              <Card className="transition hover:-translate-y-0.5 hover:shadow-[0_20px_45px_rgba(15,23,42,0.11)]" key={feature.title}>
                <h3 className="text-lg font-semibold text-slate-900">{feature.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{feature.text}</p>
                <Link className="mt-4 inline-flex text-sm font-semibold text-cyan-700 hover:text-cyan-800" href={feature.href}>
                  Mehr erfahren
                </Link>
              </Card>
            ))}
          </div>
        </section>

        <Card className="fs-fade-up fs-fade-delay-2 border-slate-700 bg-gradient-to-br from-slate-900 via-slate-800 to-cyan-950 p-8 text-white" tone="dark">
          <h2 className="text-2xl font-semibold">Bereit für den kontrollierten Pilot-Launch?</h2>
          <p className="mt-3 max-w-2xl text-sm text-slate-200">
            Wir richten FillSlot gemeinsam mit deinem Team ein, validieren die wichtigsten Flows und übergeben ein
            klares Betriebs-Setup inklusive Monitoring.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <DemoButton className="border-cyan-300 bg-cyan-300 text-slate-900 hover:bg-cyan-200" />
            <Link
              className="inline-flex items-center justify-center rounded-full border border-slate-500 px-5 py-2.5 text-sm font-semibold text-slate-100 transition hover:border-slate-300"
              href="/kontakt"
            >
              Kontakt aufnehmen
            </Link>
          </div>
        </Card>
      </PageContainer>
    </MarketingShell>
  );
}
