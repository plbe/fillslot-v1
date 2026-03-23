import { apiGet } from "@/services/api";
import type { DashboardMetrics, DashboardToday } from "@/types";

export async function getDashboardMetrics(): Promise<DashboardMetrics> {
  return apiGet<DashboardMetrics>("/api/v1/dashboard/metrics");
}

export async function getDashboardToday(): Promise<DashboardToday> {
  return apiGet<DashboardToday>("/api/v1/dashboard/today");
}
