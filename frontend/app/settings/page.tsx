"use client";

import { FormEvent, useEffect, useState } from "react";

import { AdminShell } from "@/components/admin-shell";
import { Button, Card, FeedbackMessage, Input, Textarea } from "@/components/ui";
import { me } from "@/services/auth";
import { getPracticeMe, patchPracticeSettings } from "@/services/practices";

export default function SettingsPage() {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [practiceName, setPracticeName] = useState("");
  const [reminderRule, setReminderRule] = useState("");
  const [reminderSubject, setReminderSubject] = useState("");
  const [offerSubject, setOfferSubject] = useState("");

  useEffect(() => {
    const run = async () => {
      setLoading(true);
      setError(null);
      try {
        await me();
        const practice = await getPracticeMe();
        setPracticeName(practice.name);
        setReminderRule(practice.reminder_timing_options.rule);
        setReminderSubject(practice.email_template_preview.reminder_subject);
        setOfferSubject(practice.email_template_preview.offer_subject);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Einstellungen konnten nicht geladen werden.");
      } finally {
        setLoading(false);
      }
    };
    void run();
  }, []);

  const onSaveSettings = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setMessage(null);

    try {
      await patchPracticeSettings({
        name: practiceName.trim(),
        reminder_timing_rule: reminderRule.trim(),
        reminder_channel: "email",
        reminder_subject: reminderSubject.trim(),
        offer_subject: offerSubject.trim(),
      });
      setMessage("Einstellungen gespeichert.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Einstellungen konnten nicht gespeichert werden.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <AdminShell title="Einstellungen">
      <div className="space-y-4">
        {loading ? <FeedbackMessage tone="loading">Einstellungen werden geladen ...</FeedbackMessage> : null}
        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {message ? <FeedbackMessage tone="success">{message}</FeedbackMessage> : null}

        {!loading ? (
          <Card className="rounded-2xl p-4" tone="muted">
            <form className="space-y-5" onSubmit={onSaveSettings}>
              <section className="space-y-3">
                <h2 className="text-lg font-semibold text-slate-900">Praxis</h2>
                <label className="block text-sm font-medium text-slate-700">
                  Praxisname
                  <Input
                    className="mt-1"
                    onChange={(e) => setPracticeName(e.target.value)}
                    required
                    value={practiceName}
                  />
                </label>
              </section>

              <section className="space-y-3">
                <h2 className="text-lg font-semibold text-slate-900">Reminder-Timing-Regel</h2>
                <Textarea onChange={(e) => setReminderRule(e.target.value)} value={reminderRule} />
              </section>

              <section className="space-y-3">
                <h2 className="text-lg font-semibold text-slate-900">E-Mail-Vorlagen</h2>
                <label className="block text-sm font-medium text-slate-700">
                  Betreff Erinnerung
                  <Input className="mt-1" onChange={(e) => setReminderSubject(e.target.value)} value={reminderSubject} />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Betreff Angebot
                  <Input
                    className="mt-1"
                    data-testid="settings-offer-subject"
                    onChange={(e) => setOfferSubject(e.target.value)}
                    value={offerSubject}
                  />
                </label>
              </section>
              <Button data-testid="settings-save" disabled={saving} type="submit">
                {saving ? "Wird gespeichert ..." : "Einstellungen speichern"}
              </Button>
            </form>
          </Card>
        ) : null}
      </div>
    </AdminShell>
  );
}
