"use client";

import { useEffect, useMemo, useState } from "react";

import { AdminShell } from "@/components/admin-shell";
import { Card, EmptyState, FeedbackMessage, StatusBadge, TableShell } from "@/components/ui";
import { me } from "@/services/auth";
import { getDashboardMetrics, getDashboardToday } from "@/services/dashboard";
import type { AppointmentItem, DashboardMetrics, DashboardToday } from "@/types";

const METRIC_ORDER: Array<{ key: keyof DashboardMetrics; label: string }> = [
  { key: "appointments_today", label: "Termine heute" },
  { key: "confirmed_today", label: "Bestätigt heute" },
  { key: "unconfirmed_upcoming", label: "Unbestätigt bevorstehend" },
  { key: "cancelled_count", label: "Abgesagt" },
  { key: "open_slots_count", label: "Offene Slots" },
  { key: "rebooked_count", label: "Neu vergeben" },
  { key: "confirmation_rate", label: "Bestätigungsrate %" },
  { key: "no_show_rate", label: "No-Show-Rate %" },
];

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [today, setToday] = useState<DashboardToday | null>(null);

  useEffect(() => {
    const run = async () => {
      setLoading(true);
      setError(null);
      try {
        await me();
        const [metricsRes, todayRes] = await Promise.all([getDashboardMetrics(), getDashboardToday()]);
        setMetrics(metricsRes);
        setToday(todayRes);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Dashboard konnte nicht geladen werden.");
      } finally {
        setLoading(false);
      }
    };
    void run();
  }, []);

  const metricCards = useMemo(() => {
    if (!metrics) {
      return [];
    }
    return METRIC_ORDER.map((item) => ({ label: item.label, value: metrics[item.key] }));
  }, [metrics]);

  return (
    <AdminShell title="Dashboard">
      <div className="space-y-5">
        {loading ? <FeedbackMessage tone="loading">Dashboard wird geladen ...</FeedbackMessage> : null}
        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}

        {!loading && !error && metrics && today ? (
          <div className="space-y-6">
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
              {metricCards.map((card) => (
                <Card className="rounded-2xl p-4 shadow-sm" key={card.label} tone="muted">
                  <p className="text-xs uppercase tracking-wide text-slate-500">{card.label}</p>
                  <p className="mt-1 text-2xl font-semibold text-slate-900">{card.value}</p>
                </Card>
              ))}
            </div>

            <div className="space-y-5">
              <TableSection items={today.appointments_today} title="Termine heute" />
              <TableSection items={today.open_slots} title="Offene Slots" />
              <TableSection items={today.unconfirmed_upcoming} title="Bevorstehende unbestätigte Termine" />
            </div>
          </div>
        ) : null}
      </div>
    </AdminShell>
  );
}

function TableSection({ title, items }: { title: string; items: AppointmentItem[] }) {
  return (
    <section className="space-y-2">
      <h2 className="text-lg font-semibold text-slate-900">{title}</h2>
      {items.length === 0 ? (
        <EmptyState description="Aktuell sind keine Einträge vorhanden." title="Keine Daten" />
      ) : (
        <TableShell>
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-left text-slate-600">
              <th className="px-4 py-3">Start</th>
              <th className="px-4 py-3">Patient</th>
              <th className="px-4 py-3">Typ</th>
              <th className="px-4 py-3">Behandler</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr className="border-b border-slate-100" key={item.id}>
                <td className="px-4 py-3">{formatDate(item.start_time)}</td>
                <td className="px-4 py-3">{item.patient_name ?? "-"}</td>
                <td className="px-4 py-3">{item.appointment_type}</td>
                <td className="px-4 py-3">{item.provider_name ?? "-"}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={item.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </TableShell>
      )}
    </section>
  );
}

function formatDate(value: string): string {
  return new Date(value).toLocaleString("de-DE");
}

