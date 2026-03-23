import type { Metadata } from "next";

import { DemoButton, MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer, SectionHeader } from "@/components/ui";
import { CONTACT_EMAIL, marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "Kontakt",
  description: "Demo anfragen und FillSlot-Pilot für deine Praxis in wenigen Tagen starten.",
  path: "/kontakt",
});

export default function ContactPage() {
  return (
    <MarketingShell>
      <PageContainer>
        <section className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <Card className="fs-fade-up">
            <SectionHeader
              eyebrow="Kontakt"
              subtitle="Wir planen mit dir den ersten Rollout, setzen Monitoring auf und begleiten den Start in den Livebetrieb."
              title="Starte deinen FillSlot Pilot"
            />
            <div className="mt-6 flex flex-wrap gap-3">
              <DemoButton />
              <a
                className="inline-flex items-center justify-center rounded-full border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
                href={`mailto:${CONTACT_EMAIL}?subject=FillSlot%20Kontakt`}
              >
                E-Mail schreiben
              </a>
            </div>
          </Card>

          <Card className="fs-fade-up fs-fade-delay-1" tone="dark">
            <h2 className="text-xl font-semibold">Was wir für die Demo brauchen</h2>
            <ul className="mt-4 space-y-2 text-sm text-slate-100">
              <li>- ungefähres Terminvolumen pro Woche</li>
              <li>- Anzahl Standorte und Provider</li>
              <li>- aktueller Prozess bei Ausfällen und Wartelisten</li>
              <li>- bevorzugter Go-Live-Zeitraum</li>
            </ul>
            <p className="mt-5 text-sm text-slate-200">
              Antwortzeit im Pilot: in der Regel innerhalb eines Werktages.
            </p>
          </Card>
        </section>
      </PageContainer>
    </MarketingShell>
  );
}

