import { apiGet, apiPost } from "@/services/api";
import type { ImportItem } from "@/types";

export type ImportCsvResponse = {
  import_id: string;
  filename: string;
  status: string;
  total_rows: number;
  successful_rows: number;
  failed_rows: number;
  reminders_scheduled: number;
  error_report: Array<{ row?: number; error: string }>;
};

export async function uploadCsv(file: File, fieldMapping?: string): Promise<ImportCsvResponse> {
  const formData = new FormData();
  formData.append("file", file);
  if (fieldMapping && fieldMapping.trim()) {
    formData.append("field_mapping", fieldMapping.trim());
  }
  return apiPost<ImportCsvResponse>("/api/v1/imports/csv", formData);
}

export async function listImports(): Promise<ImportItem[]> {
  const response = await apiGet<{ items: ImportItem[] }>("/api/v1/imports");
  return response.items;
}

export async function getImport(importId: string): Promise<ImportCsvResponse & { created_at: string; updated_at: string }> {
  return apiGet(`/api/v1/imports/${importId}`);
}
