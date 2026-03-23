"use client";

import { useEffect, useMemo, useState } from "react";

import { AdminShell } from "@/components/admin-shell";
import {
  Button,
  Card,
  EmptyState,
  FeedbackMessage,
  Input,
  Select,
  StatusBadge,
  TableShell,
} from "@/components/ui";
import { getAppointment, listAppointments, markNoShow, openSlot } from "@/services/appointments";
import { me } from "@/services/auth";
import { listProviders } from "@/services/practices";
import type { AppointmentItem, ProviderItem } from "@/types";

export default function AppointmentsPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [items, setItems] = useState<AppointmentItem[]>([]);
  const [providers, setProviders] = useState<ProviderItem[]>([]);
  const [selected, setSelected] = useState<AppointmentItem | null>(null);

  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [status, setStatus] = useState("");
  const [appointmentType, setAppointmentType] = useState("");
  const [providerId, setProviderId] = useState("");

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      await me();
      const [appointmentsRes, providersRes] = await Promise.all([
        listAppointments({
          date_from: dateFrom || undefined,
          date_to: dateTo || undefined,
          status: status || undefined,
          appointment_type: appointmentType || undefined,
          provider_id: providerId || undefined,
        }),
        listProviders(),
      ]);
      setItems(appointmentsRes);
      setProviders(providersRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Termine konnten nicht geladen werden.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const appointmentTypes = useMemo(() => {
    const values = new Set(items.map((item) => item.appointment_type));
    return Array.from(values.values()).sort();
  }, [items]);

  const onSelect = async (id: string) => {
    try {
      const detail = await getAppointment(id);
      setSelected(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Termindetails konnten nicht geladen werden.");
    }
  };

  const onMarkNoShow = async (id: string) => {
    try {
      await markNoShow(id);
      await load();
      if (selected?.id === id) {
        setSelected(await getAppointment(id));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "No-Show konnte nicht gesetzt werden.");
    }
  };

  const onOpenSlot = async (id: string) => {
    try {
      await openSlot(id);
      await load();
      if (selected?.id === id) {
        setSelected(await getAppointment(id));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Offer-Generierung konnte nicht gestartet werden.");
    }
  };

  return (
    <AdminShell title="Termine">
      <div className="space-y-5">
        <Card className="space-y-3 rounded-2xl p-4" tone="muted">
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
            <label className="text-sm font-medium text-slate-700">
              Von
              <Input className="mt-1" onChange={(e) => setDateFrom(e.target.value)} type="datetime-local" value={dateFrom} />
            </label>
            <label className="text-sm font-medium text-slate-700">
              Bis
              <Input className="mt-1" onChange={(e) => setDateTo(e.target.value)} type="datetime-local" value={dateTo} />
            </label>
            <label className="text-sm font-medium text-slate-700">
              Status
              <Input className="mt-1" onChange={(e) => setStatus(e.target.value)} placeholder="scheduled" value={status} />
            </label>
            <label className="text-sm font-medium text-slate-700">
              Terminart
              <Select className="mt-1" onChange={(e) => setAppointmentType(e.target.value)} value={appointmentType}>
                <option value="">Alle</option>
                {appointmentTypes.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </Select>
            </label>
            <label className="text-sm font-medium text-slate-700">
              Behandler
              <Select className="mt-1" onChange={(e) => setProviderId(e.target.value)} value={providerId}>
                <option value="">Alle</option>
                {providers.map((provider) => (
                  <option key={provider.id} value={provider.id}>
                    {provider.name}
                  </option>
                ))}
              </Select>
            </label>
          </div>
          <Button onClick={() => void load()} size="sm">
            Filter anwenden
          </Button>
        </Card>

        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {loading ? <FeedbackMessage tone="loading">Termine werden geladen ...</FeedbackMessage> : null}

        {!loading && items.length === 0 ? (
          <EmptyState description="Passe die Filter an oder importiere neue Termine." title="Keine Termine gefunden" />
        ) : (
          <TableShell>
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-left text-slate-600">
                <th className="px-4 py-3">Start</th>
                <th className="px-4 py-3">Patient</th>
                <th className="px-4 py-3">Typ</th>
                <th className="px-4 py-3">Behandler</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Aktionen</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr className="border-b border-slate-100" data-testid={`appointment-row-${item.id}`} key={item.id}>
                  <td className="px-4 py-3">{new Date(item.start_time).toLocaleString("de-DE")}</td>
                  <td className="px-4 py-3">{item.patient_name ?? "-"}</td>
                  <td className="px-4 py-3">{item.appointment_type}</td>
                  <td className="px-4 py-3">{item.provider_name ?? "-"}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={item.status} />
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-2">
                      <Button onClick={() => void onSelect(item.id)} size="sm" variant="secondary">
                        Details
                      </Button>
                      <Button onClick={() => void onMarkNoShow(item.id)} size="sm" variant="secondary">
                        No-Show
                      </Button>
                      <Button
                        data-testid={`appointment-open-slot-${item.id}`}
                        onClick={() => void onOpenSlot(item.id)}
                        size="sm"
                        variant="ghost"
                      >
                        Slot öffnen
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </TableShell>
        )}

        {selected ? (
          <Card className="rounded-2xl p-4" tone="muted">
            <h2 className="text-lg font-semibold text-slate-900">Termindetails</h2>
            <div className="mt-3 grid gap-2 text-sm text-slate-700 md:grid-cols-2">
              <p><span className="font-medium">ID:</span> {selected.id}</p>
              <p><span className="font-medium">Patient:</span> {selected.patient_name ?? "-"}</p>
              <p><span className="font-medium">Typ:</span> {selected.appointment_type}</p>
              <p><span className="font-medium">Start:</span> {new Date(selected.start_time).toLocaleString("de-DE")}</p>
              <p><span className="font-medium">Ende:</span> {new Date(selected.end_time).toLocaleString("de-DE")}</p>
              <p><span className="font-medium">Status:</span> {selected.status}</p>
              <p><span className="font-medium">Behandler:</span> {selected.provider_name ?? "-"}</p>
              <p><span className="font-medium">Standort:</span> {selected.location_name ?? "-"}</p>
              <p className="md:col-span-2"><span className="font-medium">Notizen:</span> {selected.notes ?? "-"}</p>
            </div>
          </Card>
        ) : null}
      </div>
    </AdminShell>
  );
}
