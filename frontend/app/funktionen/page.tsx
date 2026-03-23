import type { Metadata } from "next";

import { DemoButton, MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer, SectionHeader } from "@/components/ui";
import { marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "Funktionen",
  description: "Alle Kernfunktionen von FillSlot für No-Show-Reduktion, Wartelisten-Matching und stabile Praxisabläufe.",
  path: "/funktionen",
});

const FEATURES = [
  {
    title: "Automatische Slot-Nachbesetzung",
    text: "Freie Termine werden asynchron verarbeitet und nur passende Wartelisten-Einträge erhalten ein Angebot.",
  },
  {
    title: "Öffentliche Offer- und RSVP-Flows",
    text: "Patientinnen und Patienten erhalten sichere Token-Links für Angebotsannahme sowie Termin bestätigen/absagen.",
  },
  {
    title: "Praxis-Einstellungen",
    text: "Reminder-Regeln und E-Mail-Betreffzeilen sind pro Praxis persistiert und sofort wirksam.",
  },
  {
    title: "CSV-Import-Pipeline",
    text: "Termine werden validiert importiert, inklusive klarer Fehleranalyse für problematische Datensätze.",
  },
  {
    title: "Observability",
    text: "Health, Readiness und Queue-Metriken plus strukturierte Logs und Sentry-Integration.",
  },
  {
    title: "GDPR-Baseline",
    text: "Patientenexport, Anonymisierung und Retention-Job sind operationalisierbar und dokumentiert.",
  },
];

export default function FeaturesPage() {
  return (
    <MarketingShell>
      <PageContainer className="space-y-12">
        <SectionHeader
          className="fs-fade-up"
          eyebrow="Produktkern"
          subtitle="FillSlot fokussiert auf robuste Kernpfade statt Spielereien: Import, Matching, öffentliche Flows und klares Betriebsmonitoring."
          title="Funktionen für den realen Praxisbetrieb"
        />

        <section className="grid gap-4 md:grid-cols-2 fs-fade-up fs-fade-delay-1">
          {FEATURES.map((feature) => (
            <Card className="transition hover:-translate-y-0.5 hover:shadow-[0_20px_45px_rgba(15,23,42,0.11)]" key={feature.title}>
              <h2 className="text-xl font-semibold text-slate-900">{feature.title}</h2>
              <p className="mt-3 text-sm leading-relaxed text-slate-600">{feature.text}</p>
            </Card>
          ))}
        </section>

        <Card className="fs-fade-up fs-fade-delay-2 p-8" tone="dark">
          <h2 className="text-2xl font-semibold">Live sehen, wie schnell ein freier Slot neu besetzt wird?</h2>
          <p className="mt-3 max-w-2xl text-sm text-slate-200">
            In der Demo zeigen wir den kompletten Flow vom Open-Slot bis zur Offer-Annahme inklusive Queue- und
            Monitoring-Sicht.
          </p>
          <div className="mt-6">
            <DemoButton className="border-cyan-300 bg-cyan-300 text-slate-900 hover:bg-cyan-200" />
          </div>
        </Card>
      </PageContainer>
    </MarketingShell>
  );
}
