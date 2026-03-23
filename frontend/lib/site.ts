import type { Metadata } from "next";

export const SITE_NAME = "FillSlot";
export const SITE_TAGLINE = "Weniger No-Shows. Mehr planbare Auslastung für Praxen.";

const DEFAULT_SITE_URL = "https://fillslot.vercel.app";
const DEFAULT_REPO_URL = "https://github.com/plbe/fillslot";
const siteUrlEnv = process.env.NEXT_PUBLIC_SITE_URL?.trim() ?? DEFAULT_SITE_URL;
const siteUrlBase = siteUrlEnv.endsWith("/") ? siteUrlEnv.slice(0, -1) : siteUrlEnv;
const repoUrl = process.env.NEXT_PUBLIC_GITHUB_REPO_URL?.trim() ?? DEFAULT_REPO_URL;
const repoUrlBase = repoUrl.endsWith("/") ? repoUrl.slice(0, -1) : repoUrl;
const defaultDemoFormUrl = `${repoUrlBase}/issues/new?template=pilot-request.yml`;

export const SITE_URL = siteUrlBase;
export const CONTACT_EMAIL = process.env.NEXT_PUBLIC_CONTACT_EMAIL?.trim() || "hello@fillslot.app";
const demoUrl = process.env.NEXT_PUBLIC_DEMO_URL?.trim() || "";

export const DEMO_HREF = demoUrl || defaultDemoFormUrl;
export const DEMO_EXTERNAL = DEMO_HREF.startsWith("http://") || DEMO_HREF.startsWith("https://");

export const MARKETING_NAV_ITEMS = [
  { href: "/", label: "Start" },
  { href: "/funktionen", label: "Funktionen" },
  { href: "/preise", label: "Preise" },
  { href: "/kontakt", label: "Kontakt" },
];

export function absoluteUrl(path: string): string {
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }
  if (path === "/") {
    return `${siteUrlBase}/`;
  }
  return `${siteUrlBase}${path.startsWith("/") ? path : `/${path}`}`;
}

export function metadataBaseUrl(): URL {
  try {
    return new URL(siteUrlBase);
  } catch {
    return new URL(DEFAULT_SITE_URL);
  }
}

export function marketingMetadata({
  title,
  description,
  path,
}: {
  title: string;
  description: string;
  path: string;
}): Metadata {
  const resolvedTitle = title === SITE_NAME ? title : `${title} | ${SITE_NAME}`;
  return {
    title,
    description,
    alternates: {
      canonical: path,
    },
    openGraph: {
      type: "website",
      locale: "de_DE",
      url: absoluteUrl(path),
      siteName: SITE_NAME,
      title: resolvedTitle,
      description,
    },
  };
}
