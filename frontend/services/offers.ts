import { apiGet, apiPost } from "@/services/api";
import type { OfferItem } from "@/types";

export async function generateOffers(appointmentId: string): Promise<{ appointment_id: string; offers_created: number; reason: string | null }> {
  return apiPost(`/api/v1/offers/generate/${appointmentId}`);
}

export async function listOffers(): Promise<OfferItem[]> {
  const response = await apiGet<{ items: OfferItem[] }>("/api/v1/offers");
  return response.items;
}

export async function getOffer(offerId: string): Promise<OfferItem> {
  return apiGet<OfferItem>(`/api/v1/offers/${offerId}`);
}
