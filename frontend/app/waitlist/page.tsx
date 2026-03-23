"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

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
import { listAppointments } from "@/services/appointments";
import { me } from "@/services/auth";
import { listLocations, listProviders } from "@/services/practices";
import { createWaitlist, deactivateWaitlist, listWaitlist, updateWaitlist } from "@/services/waitlist";
import type { AppointmentItem, LocationItem, ProviderItem, WaitlistItem } from "@/types";

export default function WaitlistPage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [items, setItems] = useState<WaitlistItem[]>([]);
  const [appointments, setAppointments] = useState<AppointmentItem[]>([]);
  const [providers, setProviders] = useState<ProviderItem[]>([]);
  const [locations, setLocations] = useState<LocationItem[]>([]);

  const [editingId, setEditingId] = useState<string | null>(null);
  const [patientId, setPatientId] = useState("");
  const [appointmentType, setAppointmentType] = useState("");
  const [preferredWeekdays, setPreferredWeekdays] = useState("");
  const [preferredTimeFrom, setPreferredTimeFrom] = useState("");
  const [preferredTimeTo, setPreferredTimeTo] = useState("");
  const [providerId, setProviderId] = useState("");
  const [locationId, setLocationId] = useState("");
  const [active, setActive] = useState(true);

  const load = async () => {
    setLoading(true);
    setError(null);

    try {
      await me();
      const [waitlistRes, appointmentRes, providerRes, locationRes] = await Promise.all([
        listWaitlist(),
        listAppointments(),
        listProviders(),
        listLocations(),
      ]);
      setItems(waitlistRes);
      setAppointments(appointmentRes);
      setProviders(providerRes);
      setLocations(locationRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Warteliste konnte nicht geladen werden.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const patientOptions = useMemo(() => {
    const map = new Map<string, string>();
    appointments.forEach((item) => {
      if (!map.has(item.patient_id)) {
        map.set(item.patient_id, item.patient_name ?? item.patient_id);
      }
    });
    return Array.from(map.entries()).map(([id, name]) => ({ id, name }));
  }, [appointments]);

  const resetForm = () => {
    setEditingId(null);
    setPatientId("");
    setAppointmentType("");
    setPreferredWeekdays("");
    setPreferredTimeFrom("");
    setPreferredTimeTo("");
    setProviderId("");
    setLocationId("");
    setActive(true);
  };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);

    const payload = {
      patient_id: patientId,
      appointment_type: appointmentType,
      preferred_weekdays: preferredWeekdays.trim() ? preferredWeekdays.split(",").map((v) => v.trim()) : null,
      preferred_time_from: preferredTimeFrom || null,
      preferred_time_to: preferredTimeTo || null,
      provider_id: providerId || null,
      location_id: locationId || null,
      active,
    };

    try {
      if (editingId) {
        await updateWaitlist(editingId, payload);
      } else {
        await createWaitlist(payload);
      }
      resetForm();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Wartelisten-Eintrag konnte nicht gespeichert werden.");
    }
  };

  const onEdit = (item: WaitlistItem) => {
    setEditingId(item.id);
    setPatientId(item.patient_id);
    setAppointmentType(item.appointment_type);
    setPreferredWeekdays((item.preferred_weekdays ?? []).join(","));
    setPreferredTimeFrom(normalizeTimeValue(item.preferred_time_from));
    setPreferredTimeTo(normalizeTimeValue(item.preferred_time_to));
    setProviderId(item.provider_id ?? "");
    setLocationId(item.location_id ?? "");
    setActive(item.active);
  };

  const onDeactivate = async (id: string) => {
    try {
      await deactivateWaitlist(id);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Wartelisten-Eintrag konnte nicht deaktiviert werden.");
    }
  };

  return (
    <AdminShell title="Warteliste">
      <div className="space-y-5">
        <Card className="rounded-2xl p-4" tone="muted">
          <form className="grid gap-3 md:grid-cols-2" onSubmit={onSubmit}>
            <label className="text-sm font-medium text-slate-700">
              Patient
              <Select className="mt-1" onChange={(e) => setPatientId(e.target.value)} required value={patientId}>
                <option value="">Patient wählen</option>
                {patientOptions.map((option) => (
                  <option key={option.id} value={option.id}>
                    {option.name}
                  </option>
                ))}
              </Select>
            </label>

            <label className="text-sm font-medium text-slate-700">
              Terminart
              <Input
                className="mt-1"
                data-testid="waitlist-appointment-type"
                onChange={(e) => setAppointmentType(e.target.value)}
                required
                value={appointmentType}
              />
            </label>

            <label className="text-sm font-medium text-slate-700">
              Bevorzugte Wochentage (kommagetrennt)
              <Input
                className="mt-1"
                onChange={(e) => setPreferredWeekdays(e.target.value)}
                placeholder="Mo, Di, Mi"
                value={preferredWeekdays}
              />
            </label>

            <div className="grid grid-cols-2 gap-3">
              <label className="text-sm font-medium text-slate-700">
                Von
                <Input className="mt-1" onChange={(e) => setPreferredTimeFrom(e.target.value)} type="time" value={preferredTimeFrom} />
              </label>
              <label className="text-sm font-medium text-slate-700">
                Bis
                <Input className="mt-1" onChange={(e) => setPreferredTimeTo(e.target.value)} type="time" value={preferredTimeTo} />
              </label>
            </div>

            <label className="text-sm font-medium text-slate-700">
              Behandler
              <Select className="mt-1" onChange={(e) => setProviderId(e.target.value)} value={providerId}>
                <option value="">Beliebig</option>
                {providers.map((provider) => (
                  <option key={provider.id} value={provider.id}>
                    {provider.name}
                  </option>
                ))}
              </Select>
            </label>

            <label className="text-sm font-medium text-slate-700">
              Standort
              <Select className="mt-1" onChange={(e) => setLocationId(e.target.value)} value={locationId}>
                <option value="">Beliebig</option>
                {locations.map((location) => (
                  <option key={location.id} value={location.id}>
                    {location.name}
                  </option>
                ))}
              </Select>
            </label>

            <label className="mt-2 inline-flex items-center gap-2 text-sm font-medium text-slate-700 md:col-span-2">
              <input
                checked={active}
                className="h-4 w-4 rounded border-slate-300 text-cyan-600 focus:ring-cyan-500"
                onChange={(e) => setActive(e.target.checked)}
                type="checkbox"
              />
              Aktiv
            </label>

            <div className="flex flex-wrap gap-2 md:col-span-2">
              <Button data-testid="waitlist-submit" type="submit">{editingId ? "Eintrag aktualisieren" : "Eintrag anlegen"}</Button>
              {editingId ? (
                <Button onClick={resetForm} type="button" variant="secondary">
                  Bearbeitung abbrechen
                </Button>
              ) : null}
            </div>
          </form>
        </Card>

        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {loading ? <FeedbackMessage tone="loading">Warteliste wird geladen ...</FeedbackMessage> : null}

        {!loading && items.length === 0 ? (
          <EmptyState description="Lege den ersten Wartelisten-Eintrag über das Formular an." title="Keine Einträge" />
        ) : (
          <TableShell>
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-left text-slate-600">
                <th className="px-4 py-3">Patient</th>
                <th className="px-4 py-3">Typ</th>
                <th className="px-4 py-3">Wochentage / Zeit</th>
                <th className="px-4 py-3">Behandler</th>
                <th className="px-4 py-3">Standort</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Aktionen</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr className="border-b border-slate-100" key={item.id}>
                  <td className="px-4 py-3">{item.patient_name ?? item.patient_id}</td>
                  <td className="px-4 py-3">{item.appointment_type}</td>
                  <td className="px-4 py-3">
                    {(item.preferred_weekdays ?? []).join(", ") || "beliebig"}
                    <br />
                    {item.preferred_time_from || "--:--"} - {item.preferred_time_to || "--:--"}
                  </td>
                  <td className="px-4 py-3">{item.provider_name ?? "beliebig"}</td>
                  <td className="px-4 py-3">{item.location_name ?? "beliebig"}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={item.active ? "aktiv" : "inaktiv"} />
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-2">
                      <Button onClick={() => onEdit(item)} size="sm" variant="secondary">
                        Bearbeiten
                      </Button>
                      <Button onClick={() => void onDeactivate(item.id)} size="sm" variant="ghost">
                        Deaktivieren
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </TableShell>
        )}
      </div>
    </AdminShell>
  );
}

function normalizeTimeValue(value: string | null): string {
  if (!value) {
    return "";
  }
  return value.length >= 5 ? value.slice(0, 5) : value;
}
