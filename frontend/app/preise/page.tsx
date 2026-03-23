import type { Metadata } from "next";

import { DemoButton, MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer, SectionHeader } from "@/components/ui";
import { marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "Preise",
  description: "Transparente Pilot-Preisstruktur für FillSlot mit schneller Implementierung und planbaren Betriebskosten.",
  path: "/preise",
});

export default function PricingPage() {
  return (
    <MarketingShell>
      <PageContainer className="space-y-12">
        <SectionHeader
          className="fs-fade-up"
          eyebrow="Preise"
          subtitle="v1.0.0 ist auf kontrollierten Rollout ausgelegt: klare Pakete, klare SLA-Erwartung, klarer Betriebsrahmen."
          title="Pilot-Pakete ohne versteckte Kosten"
        />

        <section className="grid gap-5 lg:grid-cols-2 fs-fade-up fs-fade-delay-1">
          <Card>
            <p className="text-sm font-semibold uppercase tracking-wider text-cyan-700">Pilot</p>
            <h2 className="mt-2 text-2xl font-semibold text-slate-900">ab 490 EUR / Monat</h2>
            <p className="mt-3 text-sm text-slate-600">
              Für erste Standorte, die den End-to-End-Flow produktiv testen wollen.
            </p>
            <ul className="mt-5 space-y-2 text-sm text-slate-700">
              <li>- 1 Praxisstandort</li>
              <li>- RSVP + Offer-Flows inkl. Monitoring</li>
              <li>- Onboarding in 1 Werktag</li>
              <li>- E-Mail-Versand via Resend</li>
            </ul>
          </Card>

          <Card tone="dark">
            <p className="text-sm font-semibold uppercase tracking-wider text-cyan-200">Growth</p>
            <h2 className="mt-2 text-2xl font-semibold">ab 890 EUR / Monat</h2>
            <p className="mt-3 text-sm text-slate-200">
              Für Praxen mit höherem Volumen und aktivem Hypercare-Bedarf.
            </p>
            <ul className="mt-5 space-y-2 text-sm text-slate-100">
              <li>- mehrere Standorte / Provider</li>
              <li>- erweiterte Queue- und DLQ-Schwellen</li>
              <li>- priorisierte Betriebsbegleitung</li>
              <li>- monatlicher Performance-Review</li>
            </ul>
          </Card>
        </section>

        <Card className="fs-fade-up fs-fade-delay-2 p-8">
          <h2 className="text-2xl font-semibold text-slate-900">Individuelles Angebot für Praxisgruppen</h2>
          <p className="mt-3 max-w-2xl text-sm text-slate-600">
            Wenn du mehrere Teams oder Standorte gleichzeitig onboarden willst, planen wir Rollout, Monitoring und
            Support-Setup gemeinsam.
          </p>
          <div className="mt-6">
            <DemoButton />
          </div>
        </Card>
      </PageContainer>
    </MarketingShell>
  );
}

