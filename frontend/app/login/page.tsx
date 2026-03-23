"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";

import { Button, Card, FeedbackMessage, Input, PageContainer } from "@/components/ui";
import { GITHUB_REPO_URL, SHOWCASE_MODE } from "@/lib/mode";
import { ApiError } from "@/services/api";
import { me, login } from "@/services/auth";

export default function LoginPage() {
  const [email, setEmail] = useState("admin@fillslot.local");
  const [password, setPassword] = useState("password123");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (SHOWCASE_MODE) {
      return;
    }
    const run = async () => {
      try {
        await me();
        window.location.href = "/dashboard";
      } catch {
        // session missing/invalid -> stay on login
      }
    };
    void run();
  }, []);

  if (SHOWCASE_MODE) {
    return (
      <PageContainer className="max-w-3xl" width="narrow">
        <Card className="mt-8 p-6">
          <h1 className="text-2xl font-semibold text-slate-900">Vorschau-Modus aktiv</h1>
          <p className="mt-2 text-sm text-slate-600">
            Dieser Deploy zeigt nur die oeffentliche Vorschau. Login und Praxisfunktionen sind in dieser Umgebung
            deaktiviert.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <a
              className="inline-flex items-center justify-center rounded-xl border border-cyan-600 bg-cyan-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-cyan-500"
              data-testid="showcase-github-link"
              href={GITHUB_REPO_URL}
              rel="noreferrer"
              target="_blank"
            >
              Quellcode auf GitHub
            </a>
            <Link
              className="inline-flex items-center justify-center rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 transition hover:border-slate-400 hover:bg-slate-50"
              href="/"
            >
              Zur Startseite
            </Link>
          </div>
        </Card>
      </PageContainer>
    );
  }

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoading(true);
    setError(null);

    try {
      await login(email.trim(), password);
      window.location.href = "/dashboard";
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Anmeldung fehlgeschlagen.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageContainer className="max-w-xl" width="narrow">
      <Card className="mt-8 p-6">
        <h1 className="text-2xl font-semibold text-slate-900">FillSlot Login</h1>
        <p className="mt-2 text-sm text-slate-600">Melde dich mit deinem Praxis-Konto an.</p>

        <form className="mt-6 space-y-4" onSubmit={onSubmit}>
          <label className="block text-sm font-medium text-slate-700" htmlFor="email">
            E-Mail
            <Input
              className="mt-1"
              data-testid="login-email"
              id="email"
              onChange={(e) => setEmail(e.target.value)}
              required
              type="email"
              value={email}
            />
          </label>

          <label className="block text-sm font-medium text-slate-700" htmlFor="password">
            Passwort
            <Input
              className="mt-1"
              data-testid="login-password"
              id="password"
              onChange={(e) => setPassword(e.target.value)}
              required
              type="password"
              value={password}
            />
          </label>

          {error ? <FeedbackMessage tone="error">{error}</FeedbackMessage> : null}

          <Button data-testid="login-submit" disabled={loading} fullWidth type="submit">
            {loading ? "Wird angemeldet ..." : "Anmelden"}
          </Button>
        </form>
      </Card>
    </PageContainer>
  );
}
