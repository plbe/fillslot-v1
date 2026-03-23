import { apiGet, apiPost } from "@/services/api";
import type { AuthResponse } from "@/types";

export async function login(email: string, password: string): Promise<AuthResponse> {
  return apiPost<AuthResponse>("/api/v1/auth/login", {
    email,
    password,
  });
}

export async function me(): Promise<{ user: AuthResponse["user"]; practice: AuthResponse["practice"] }> {
  return apiGet("/api/v1/auth/me");
}

export async function logout(): Promise<void> {
  await apiPost("/api/v1/auth/logout");
}
