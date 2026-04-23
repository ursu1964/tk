const DEFAULT_API_BASE = "/api";

export function getApiBaseUrl(): string {
  return (import.meta as ImportMeta & { env?: { VITE_API_BASE_URL?: string } }).env?.VITE_API_BASE_URL ?? DEFAULT_API_BASE;
}

export function getAbsoluteApiBaseUrl(): string {
  const base = getApiBaseUrl();
  if (/^https?:\/\//i.test(base)) {
    return base.replace(/\/$/, "");
  }

  const origin =
    typeof window !== "undefined" && window.location?.origin
      ? window.location.origin
      : "http://localhost";

  return new URL(base, origin).toString().replace(/\/$/, "");
}
