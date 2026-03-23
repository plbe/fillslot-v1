"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { PageShell } from "@/components/page-shell";
import { Button, FeedbackMessage, StatusBadge } from "@/components/ui";
import { cancelPublicRsvp, confirmPublicRsvp, getPublicRsvp } from "@/services/public";
import type { PublicRsvp } from "@/types";

export default function PublicRsvpPage() {
  const params = useParams<{ token: string }>();
  const token = params?.token ?? "";

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resultMessage, setResultMessage] = useState<string | null>(null);
  const [data, setData] = useState<PublicRsvp | null>(null);

  useEffect(() => {
    const run = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await getPublicRsvp(token);
        setData(response);
      } catch (err) {
        setError(err instanceof Error ? err.message : "RSVP-Token konnte nicht geladen werden.");
      } finally {
        setLoading(false);
      }
    };

    if (token) {
      void run();
    }
  }, [token]);

  const onConfirm = async () => {
    setSubmitting(true);
    setError(null);
    setResultMessage(null);
    try {
      const response = await confirmPublicRsvp(token);
      setResultMessage(`Terminstatus: ${response.appointment_status}`);
      setData((prev) =>
        prev
          ? {
              ...prev,
              appointment_status: response.appointment_status,
              reminder_response_status: response.reminder_response_status,
            }
          : prev,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Termin konnte nicht bestätigt werden.");
    } finally {
      setSubmitting(false);
    }
  };

  const onCancel = async () => {
    setSubmitting(true);
    setError(null);
    setResultMessage(null);
    try {
      const response = await cancelPublicRsvp(token);
      setResultMessage(`Terminstatus: ${response.appointment_status}`);
      setData((prev) =>
        prev
          ? {
              ...prev,
              appointment_status: response.appointment_status,
              reminder_response_status: response.reminder_response_status,
            }
          : prev,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Termin konnte nicht abgesagt werden.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageShell title="Termin bestätigen oder absagen">
      <div className="space-y-3">
        {loading ? <FeedbackMessage tone="loading">Daten werden geladen ...</FeedbackMessage> : null}
        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {resultMessage ? <FeedbackMessage tone="success">{resultMessage}</FeedbackMessage> : null}

        {data ? (
          <div className="space-y-3 text-sm text-slate-700">
            <p><span className="font-medium">Praxis:</span> {data.practice_name}</p>
            <p><span className="font-medium">Termin:</span> {new Date(data.appointment_start).toLocaleString("de-DE")}</p>
            <p className="flex items-center gap-2"><span className="font-medium">Status:</span> <StatusBadge status={data.appointment_status} /></p>
            <p><span className="font-medium">Antwort:</span> {data.reminder_response_status}</p>

            <div className="mt-4 flex gap-2">
              <Button data-testid="public-rsvp-confirm" disabled={submitting} onClick={() => void onConfirm()}>
                Bestätigen
              </Button>
              <Button data-testid="public-rsvp-cancel" disabled={submitting} onClick={() => void onCancel()} variant="secondary">
                Absagen
              </Button>
            </div>
          </div>
        ) : null}
      </div>
    </PageShell>
  );
}
