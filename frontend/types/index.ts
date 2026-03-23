export type AuthUser = {
  id: string;
  practice_id: string;
  email: string;
  role: string;
  is_active: boolean;
};

export type PracticeSummary = {
  id: string;
  name: string;
  subscription_status: string;
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
  user: AuthUser;
  practice: PracticeSummary;
};

export type DashboardMetrics = {
  appointments_today: number;
  confirmed_today: number;
  unconfirmed_upcoming: number;
  cancelled_count: number;
  open_slots_count: number;
  rebooked_count: number;
  no_show_rate: number;
  confirmation_rate: number;
};

export type AppointmentItem = {
  id: string;
  practice_id: string;
  patient_id: string;
  patient_name: string | null;
  appointment_type: string;
  start_time: string;
  end_time: string;
  status: string;
  source: string;
  notes: string | null;
  provider_id: string | null;
  provider_name: string | null;
  location_id: string | null;
  location_name: string | null;
  created_at?: string;
  updated_at?: string;
};

export type DashboardToday = {
  appointments_today: AppointmentItem[];
  open_slots: AppointmentItem[];
  unconfirmed_upcoming: AppointmentItem[];
};

export type ImportItem = {
  id: string;
  filename: string;
  status: string;
  total_rows: number;
  successful_rows: number;
  failed_rows: number;
  created_at: string;
  updated_at: string;
};

export type WaitlistItem = {
  id: string;
  practice_id: string;
  patient_id: string;
  patient_name: string | null;
  appointment_type: string;
  preferred_weekdays: string[] | null;
  preferred_time_from: string | null;
  preferred_time_to: string | null;
  provider_id: string | null;
  provider_name: string | null;
  location_id: string | null;
  location_name: string | null;
  active: boolean;
  created_at: string;
  updated_at: string;
};

export type ProviderItem = {
  id: string;
  name: string;
  specialty: string | null;
};

export type LocationItem = {
  id: string;
  name: string;
  address: string | null;
};

export type OfferItem = {
  id: string;
  appointment_id: string;
  appointment_start: string | null;
  appointment_status: string | null;
  waitlist_entry_id: string;
  waitlist_patient: string | null;
  status: string;
  sent_at: string | null;
  expires_at: string;
  accepted_at: string | null;
};

export type PublicRsvp = {
  token: string;
  practice_name: string;
  appointment_id: string;
  appointment_type: string;
  appointment_start: string;
  appointment_end: string;
  appointment_status: string;
  reminder_delivery_status: string;
  reminder_response_status: string;
};

export type PublicOffer = {
  token: string;
  offer_id: string;
  status: string;
  practice_name: string;
  appointment_id: string;
  appointment_start: string;
  appointment_end: string;
  expires_at: string;
  can_accept: boolean;
  message: string;
};
