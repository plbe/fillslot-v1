import type { Metadata } from "next";

import { MarketingShell } from "@/components/marketing-shell";
import { Card, PageContainer } from "@/components/ui";
import { marketingMetadata } from "@/lib/site";

export const metadata: Metadata = marketingMetadata({
  title: "Impressum",
  description: "Anbieterkennzeichnung für FillSlot.",
  path: "/impressum",
});

export default function LegalNoticePage() {
  return (
    <MarketingShell>
      <PageContainer width="narrow">
        <Card className="fs-fade-up p-7">
          <h1 className="text-3xl font-semibold text-slate-900">Impressum</h1>
          <p className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
            Wichtiger Hinweis: Platzhaltertext. Vor einer rechtssicheren Veröffentlichung müssen die finalen
            Unternehmensdaten vollständig eingetragen und geprüft werden.
          </p>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">Angaben gemäß § 5 TMG</h2>
            <p>[UNTERNEHMENSNAME]</p>
            <p>[STRASSE HAUSNUMMER]</p>
            <p>[PLZ ORT]</p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">Vertreten durch</h2>
            <p>[GESCHÄFTSFÜHRUNG]</p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">Kontakt</h2>
            <p>Telefon: [TELEFONNUMMER]</p>
            <p>E-Mail: [E-MAIL-ADRESSE]</p>
          </section>

          <section className="mt-7 space-y-3 text-sm text-slate-700">
            <h2 className="text-lg font-semibold text-slate-900">USt-IdNr.</h2>
            <p>[UST-ID ODER HINWEIS NICHT VORHANDEN]</p>
          </section>
        </Card>
      </PageContainer>
    </MarketingShell>
  );
}

