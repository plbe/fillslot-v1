import { apiGet, apiPost } from "@/services/api";
import type { PublicOffer, PublicRsvp } from "@/types";

export async function getPublicRsvp(token: string): Promise<PublicRsvp> {
  return apiGet<PublicRsvp>(`/api/v1/public/rsvp/${token}`);
}

export async function confirmPublicRsvp(token: string): Promise<{ appointment_status: string; reminder_response_status: string }> {
  return apiPost(`/api/v1/public/rsvp/${token}/confirm`);
}

export async function cancelPublicRsvp(token: string): Promise<{
  appointment_status: string;
  reminder_response_status: string;
  offer_generation_triggered: boolean;
}> {
  return apiPost(`/api/v1/public/rsvp/${token}/cancel`);
}

export async function getPublicOffer(token: string): Promise<PublicOffer> {
  return apiGet<PublicOffer>(`/api/v1/public/offer/${token}`);
}

export async function acceptPublicOffer(token: string): Promise<{ status: string; message: string; offer_id: string; appointment_id: string }> {
  return apiPost(`/api/v1/public/offer/${token}/accept`);
}
