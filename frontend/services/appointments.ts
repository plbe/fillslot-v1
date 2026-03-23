import { apiGet, apiPatch, apiPost } from "@/services/api";
import type { AppointmentItem } from "@/types";

export type AppointmentFilters = {
  date_from?: string;
  date_to?: string;
  status?: string;
  appointment_type?: string;
  provider_id?: string;
};

export async function listAppointments(filters: AppointmentFilters = {}): Promise<AppointmentItem[]> {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value) {
      params.set(key, value);
    }
  });

  const query = params.toString();
  const response = await apiGet<{ items: AppointmentItem[] }>(`/api/v1/appointments${query ? `?${query}` : ""}`);
  return response.items;
}

export async function getAppointment(id: string): Promise<AppointmentItem> {
  return apiGet<AppointmentItem>(`/api/v1/appointments/${id}`);
}

export async function patchAppointment(
  id: string,
  payload: Partial<Pick<AppointmentItem, "appointment_type" | "start_time" | "end_time" | "notes">> & {
    provider_id?: string | null;
    location_id?: string | null;
  },
): Promise<AppointmentItem> {
  return apiPatch<AppointmentItem>(`/api/v1/appointments/${id}`, payload);
}

export async function markNoShow(id: string): Promise<{ appointment_id: string; status: string }> {
  return apiPost(`/api/v1/appointments/${id}/mark-no-show`);
}

export async function openSlot(id: string): Promise<{ appointment_id: string; status: string; offer_generation_triggered: boolean }> {
  return apiPost(`/api/v1/appointments/${id}/open-slot`);
}
