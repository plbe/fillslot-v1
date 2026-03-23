import { API_BASE_URL } from "@/lib/config";
import * as Sentry from "@sentry/nextjs";

export type ApiErrorShape = {
  detail?: string;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

let ongoingRefresh: Promise<void> | null = null;

function createRequestId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `req-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function getCookie(name: string): string | null {
  if (typeof document === "undefined") {
    return null;
  }
  const escaped = name.replace(/[-[\]/{}()*+?.\\^$|]/g, "\\$&");
  const match = document.cookie.match(new RegExp(`(?:^|; )${escaped}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
}

function maybeAttachCsrf(headers: Headers, method: string): void {
  const normalized = method.toUpperCase();
  if (normalized !== "POST" && normalized !== "PUT" && normalized !== "PATCH" && normalized !== "DELETE") {
    return;
  }
  const csrfToken = getCookie("fillslot_csrf");
  if (csrfToken) {
    headers.set("X-CSRF-Token", csrfToken);
  }
}

async function tryRefreshSession(): Promise<void> {
  if (!ongoingRefresh) {
    ongoingRefresh = (async () => {
      const response = await fetch(`${API_BASE_URL}/api/v1/auth/refresh`, {
        method: "POST",
        credentials: "include",
        cache: "no-store",
      });
      if (!response.ok) {
        throw new Error("Session refresh failed");
      }
    })().finally(() => {
      ongoingRefresh = null;
    });
  }
  return ongoingRefresh;
}

export async function apiRequest<T>(path: string, init: RequestInit = {}, retryOn401 = true): Promise<T> {
  const headers = new Headers(init.headers);
  const method = init.method ?? "GET";
  if (!headers.has("X-Request-ID")) {
    headers.set("X-Request-ID", createRequestId());
  }
  const isFormData = typeof FormData !== "undefined" && init.body instanceof FormData;
  if (!isFormData && !headers.has("Content-Type") && init.body !== undefined) {
    headers.set("Content-Type", "application/json");
  }
  maybeAttachCsrf(headers, method);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers,
      cache: "no-store",
      credentials: "include",
    });
  } catch (err) {
    Sentry.withScope((scope) => {
      scope.setTag("api.path", path);
      scope.setTag("api.method", method.toUpperCase());
      scope.setLevel("error");
      scope.setContext("api_request", {
        path,
        method: method.toUpperCase(),
      });
      Sentry.captureException(err);
    });
    throw err;
  }

  if (!response.ok) {
    if (
      response.status === 401 &&
      retryOn401 &&
      !path.startsWith("/api/v1/auth/login") &&
      !path.startsWith("/api/v1/auth/register") &&
      !path.startsWith("/api/v1/auth/refresh") &&
      !path.startsWith("/api/v1/public/")
    ) {
      try {
        await tryRefreshSession();
        return apiRequest<T>(path, init, false);
      } catch {
        // fall through to standard error handling
      }
    }

    let message = `Request failed (${response.status})`;
    try {
      const body = (await response.json()) as ApiErrorShape;
      if (typeof body.detail === "string" && body.detail.trim()) {
        message = body.detail;
      }
    } catch {
      // fallback to default message
    }
    if (response.status >= 500) {
      Sentry.withScope((scope) => {
        scope.setTag("api.path", path);
        scope.setTag("api.method", method.toUpperCase());
        scope.setTag("api.status", String(response.status));
        scope.setLevel("error");
        scope.setContext("api_error", {
          path,
          method: method.toUpperCase(),
          status: response.status,
          message,
        });
        Sentry.captureMessage(`API ${method.toUpperCase()} ${path} failed (${response.status})`);
      });
    }
    throw new ApiError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export async function apiGet<T>(path: string): Promise<T> {
  return apiRequest<T>(path, { method: "GET" });
}

export async function apiPost<T>(path: string, body?: unknown): Promise<T> {
  const init: RequestInit = {
    method: "POST",
  };

  if (body !== undefined) {
    init.body = body instanceof FormData ? body : JSON.stringify(body);
  }

  return apiRequest<T>(path, init);
}

export async function apiPatch<T>(path: string, body: unknown): Promise<T> {
  return apiRequest<T>(path, {
    method: "PATCH",
    body: JSON.stringify(body),
  });
}
