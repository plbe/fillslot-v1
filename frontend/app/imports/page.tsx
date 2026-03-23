"use client";

import { FormEvent, useEffect, useState } from "react";

import { AdminShell } from "@/components/admin-shell";
import {
  Button,
  Card,
  EmptyState,
  FeedbackMessage,
  Input,
  StatusBadge,
  TableShell,
  Textarea,
} from "@/components/ui";
import { me } from "@/services/auth";
import { getImport, listImports, uploadCsv } from "@/services/imports";
import type { ImportItem } from "@/types";

type ImportDetail = {
  id?: string;
  import_id?: string;
  status: string;
  total_rows: number;
  successful_rows: number;
  failed_rows: number;
  reminders_scheduled?: number;
  error_report?: unknown;
};

export default function ImportsPage() {
  const [file, setFile] = useState<File | null>(null);
  const [fieldMapping, setFieldMapping] = useState("{}");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [items, setItems] = useState<ImportItem[]>([]);
  const [selectedDetail, setSelectedDetail] = useState<ImportDetail | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      await me();
      const imports = await listImports();
      setItems(imports);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Importe konnten nicht geladen werden.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const onUpload = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!file) {
      setError("Bitte wähle eine CSV-Datei aus.");
      return;
    }

    setUploading(true);
    setError(null);
    setSelectedDetail(null);

    try {
      const result = await uploadCsv(file, fieldMapping);
      setSelectedDetail(result as ImportDetail);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import fehlgeschlagen.");
    } finally {
      setUploading(false);
    }
  };

  const onSelectImport = async (importId: string) => {
    try {
      const detail = await getImport(importId);
      setSelectedDetail(detail as ImportDetail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Importdetails konnten nicht geladen werden.");
    }
  };

  return (
    <AdminShell title="Importe">
      <div className="space-y-5">
        <Card className="space-y-4 rounded-2xl p-4" tone="muted">
          <h2 className="text-lg font-semibold text-slate-900">CSV-Import starten</h2>
          <form className="space-y-4" onSubmit={onUpload}>
            <label className="block text-sm font-medium text-slate-700">
              CSV-Datei
              <Input
                accept=".csv,text/csv"
                className="mt-1 block h-auto py-2"
                data-testid="import-file"
                onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                type="file"
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Feld-Mapping (JSON)
              <Textarea
                className="mt-1 min-h-28 font-mono text-xs"
                data-testid="import-mapping"
                onChange={(event) => setFieldMapping(event.target.value)}
                value={fieldMapping}
              />
            </label>
            <Button data-testid="import-start" disabled={uploading} type="submit">
              {uploading ? "Import läuft ..." : "Import starten"}
            </Button>
          </form>
        </Card>

        {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}
        {loading ? <FeedbackMessage tone="loading">Importe werden geladen ...</FeedbackMessage> : null}

        <section className="space-y-2">
          <h2 className="text-lg font-semibold text-slate-900">Import-Verlauf</h2>
          {!loading && items.length === 0 ? (
            <EmptyState description="Noch keine CSV-Importe vorhanden." title="Keine Importe" />
          ) : (
            <TableShell>
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-left text-slate-600">
                  <th className="px-4 py-3">Datei</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Zeilen</th>
                  <th className="px-4 py-3">Erfolgreich</th>
                  <th className="px-4 py-3">Fehlgeschlagen</th>
                  <th className="px-4 py-3">Aktion</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr className="border-b border-slate-100" key={item.id}>
                    <td className="px-4 py-3">{item.filename}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={item.status} />
                    </td>
                    <td className="px-4 py-3">{item.total_rows}</td>
                    <td className="px-4 py-3">{item.successful_rows}</td>
                    <td className="px-4 py-3">{item.failed_rows}</td>
                    <td className="px-4 py-3">
                      <Button onClick={() => void onSelectImport(item.id)} size="sm" variant="secondary">
                        Details
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </TableShell>
          )}
        </section>

        {selectedDetail ? (
          <Card className="rounded-2xl p-4" tone="muted">
            <h2 className="text-lg font-semibold text-slate-900" data-testid="import-detail">Import-Detail</h2>
            <div className="mt-3 grid gap-2 text-sm text-slate-700 md:grid-cols-2">
              <p><span className="font-medium">Import-ID:</span> {selectedDetail.import_id ?? selectedDetail.id}</p>
              <p><span className="font-medium">Status:</span> {selectedDetail.status}</p>
              <p><span className="font-medium">Zeilen:</span> {selectedDetail.total_rows}</p>
              <p><span className="font-medium">Erfolgreich:</span> {selectedDetail.successful_rows}</p>
              <p><span className="font-medium">Fehlgeschlagen:</span> {selectedDetail.failed_rows}</p>
              <p><span className="font-medium">Reminder geplant:</span> {selectedDetail.reminders_scheduled ?? "-"}</p>
            </div>
            <div className="mt-4">
              <p className="text-sm font-medium text-slate-800">Fehlerreport</p>
              <pre className="mt-2 max-h-64 overflow-auto rounded-2xl bg-slate-900 p-3 text-xs text-slate-100">
                {JSON.stringify(selectedDetail.error_report ?? [], null, 2)}
              </pre>
            </div>
          </Card>
        ) : null}
      </div>
    </AdminShell>
  );
}
