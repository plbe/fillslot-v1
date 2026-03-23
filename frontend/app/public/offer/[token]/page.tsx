"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { PageShell } from "@/components/page-shell";
import { Button, FeedbackMessage, StatusBadge } from "@/components/ui";
import { acceptPublicOffer, getPublicOffer } from "@/services/public";
import type { PublicOffer } from "@/types";

export default function PublicOfferPage() {
  const params = useParams<{ token: string }>();
  const token = params?.token ?? "";

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resultMessage, setResultMessage] = useState<string | null>(null);
  const [data, setData] = useState<PublicOffer | null>(null);

  useEffect(() => {
    const run = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await getPublicOffer(token);
        setData(response);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Offer-Token konnte nicht geladen werden.");
      } finally {
        setLoading(false);
      }
    };

    if (token) {
      void run();
    }
  }, [token]);

  const onAccept = async () => {
    setSubmitting(true);
    setError(null);
    setResultMessage(null);

    try {
      const response = await acceptPublicOffer(token);
      setResultMessage(response.message);
      setData((prev) => (prev ? { ...prev, status: response.status, can_accept: false, message: response.message } : prev));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Terminangebot konnte nicht angenommen werden.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageShell title="Freien Termin annehmen">
      <div className="space-y-3">
        {loading ? <FeedbackMessage tone="loading">Daten werden geladen ...</FeedbackMessage> : null}
        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {resultMessage ? <FeedbackMessage tone="success">{resultMessage}</FeedbackMessage> : null}

        {data ? (
          <div className="space-y-3 text-sm text-slate-700">
            <p><span className="font-medium">Praxis:</span> {data.practice_name}</p>
            <p><span className="font-medium">Termin:</span> {new Date(data.appointment_start).toLocaleString("de-DE")}</p>
            <p className="flex items-center gap-2"><span className="font-medium">Status:</span> <StatusBadge status={data.status} /></p>
            <p><span className="font-medium">Hinweis:</span> {data.message}</p>

            <Button
              className="mt-2"
              data-testid="public-offer-accept"
              disabled={!data.can_accept || submitting}
              onClick={() => void onAccept()}
            >
              Termin annehmen
            </Button>
          </div>
        ) : null}
      </div>
    </PageShell>
  );
}
