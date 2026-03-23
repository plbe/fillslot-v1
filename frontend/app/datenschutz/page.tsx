import type { Metadata } from "next";

import { MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer } from "@/components/ui";
import { marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "Datenschutz",
  description: "Datenschutzinformationen für FillSlot.",
  path: "/datenschutz",
});

export default function PrivacyPage() {
  return (
    <MarketingShell>
      <PageContainer width="narrow">
        <Card className="fs-fade-up p-7">
          <h1 className="text-3xl font-semibold text-slate-900">Datenschutz</h1>
          <p className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
            Wichtiger Hinweis: Platzhaltertext. Vor einer rechtssicheren Veröffentlichung müssen die finalen,
            juristisch geprüften Datenschutzinhalte eingefügt werden.
          </p>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">1. Verantwortliche Stelle</h2>
            <p>[UNTERNEHMENSNAME, ANSCHRIFT, KONTAKT]</p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">2. Verarbeitete Daten</h2>
            <p>
              Wir verarbeiten technische Zugriffsdaten, Kontaktanfragen und betriebsnotwendige Nutzungsdaten zur
              Bereitstellung und Sicherheit des Dienstes.
            </p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">3. Zwecke und Rechtsgrundlagen</h2>
            <p>
              Die Verarbeitung erfolgt zur Vertragserfüllung, zur Sicherheit des Betriebs und zur Bearbeitung von
              Anfragen gemäß Art. 6 DSGVO.
            </p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">4. Speicherdauer</h2>
            <p>
              Daten werden entsprechend definierter Retention-Policies gespeichert und nach Ablauf der Fristen gelöscht
              oder anonymisiert.
            </p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">5. Betroffenenrechte</h2>
            <p>
              Auskunft, Berichtigung, Löschung, Einschränkung und Datenübertragbarkeit können über die
              Kontaktadresse geltend gemacht werden.
            </p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">6. Kontakt zum Datenschutz</h2>
            <p>[KONTAKT DATENSCHUTZ / DSB]</p>
          </section>
        </Card>
      </PageContainer>
    </MarketingShell>
  );
}

