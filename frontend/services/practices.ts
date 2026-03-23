import { apiGet, apiPatch, apiPost } from "@/services/api";
import type { LocationItem, ProviderItem } from "@/types";

export type PracticeSettings = {
  id: string;
  name: string;
  subscription_status: string;
  reminder_timing_options: {
    rule: string;
    channel: string;
  };
  email_template_preview: {
    reminder_subject: string;
    offer_subject: string;
  };
  created_at: string;
  updated_at: string;
};

export async function getPracticeMe(): Promise<PracticeSettings> {
  return apiGet<PracticeSettings>("/api/v1/practices/me");
}

export type PracticeSettingsUpdate = {
  name?: string;
  reminder_timing_rule?: string;
  reminder_channel?: string;
  reminder_subject?: string;
  offer_subject?: string;
};

export async function patchPracticeSettings(payload: PracticeSettingsUpdate): Promise<PracticeSettings> {
  return apiPatch("/api/v1/practices/me", payload);
}

export async function patchPracticeName(name: string): Promise<PracticeSettings> {
  return patchPracticeSettings({ name });
}

export async function listProviders(): Promise<ProviderItem[]> {
  const response = await apiGet<{ items: ProviderItem[] }>("/api/v1/practices/providers");
  return response.items;
}

export async function createProvider(payload: { name: string; specialty?: string | null }): Promise<ProviderItem> {
  return apiPost("/api/v1/practices/providers", payload);
}

export async function listLocations(): Promise<LocationItem[]> {
  const response = await apiGet<{ items: LocationItem[] }>("/api/v1/practices/locations");
  return response.items;
}

export async function createLocation(payload: { name: string; address?: string | null }): Promise<LocationItem> {
  return apiPost("/api/v1/practices/locations", payload);
}
