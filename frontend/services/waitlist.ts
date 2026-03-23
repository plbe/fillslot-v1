import { apiGet, apiPatch, apiPost, apiRequest } from "@/services/api";
import type { WaitlistItem } from "@/types";

export type WaitlistPayload = {
  patient_id: string;
  appointment_type: string;
  preferred_weekdays?: string[] | null;
  preferred_time_from?: string | null;
  preferred_time_to?: string | null;
  provider_id?: string | null;
  location_id?: string | null;
  active?: boolean;
};

export async function listWaitlist(): Promise<WaitlistItem[]> {
  const response = await apiGet<{ items: WaitlistItem[] }>("/api/v1/waitlist");
  return response.items;
}

export async function createWaitlist(payload: WaitlistPayload): Promise<WaitlistItem> {
  return apiPost<WaitlistItem>("/api/v1/waitlist", payload);
}

export async function updateWaitlist(id: string, payload: Partial<WaitlistPayload>): Promise<WaitlistItem> {
  return apiPatch<WaitlistItem>(`/api/v1/waitlist/${id}`, payload);
}

export async function deactivateWaitlist(id: string): Promise<{ id: string; active: boolean; message: string }> {
  return apiRequest<{ id: string; active: boolean; message: string }>(`/api/v1/waitlist/${id}`, {
    method: "DELETE",
  });
}
