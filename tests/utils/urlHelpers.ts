import { Page } from '@playwright/test';

/**
 * URL Helpers — pure utility functions for URL construction and network waits.
 * No Playwright fixtures needed — plain functions, importable anywhere.
 */

/** Ensure a URL is absolute. Prepends baseURL if the path starts with '/'. */
export function ensureAbsolute(path: string, baseURL: string): string {
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path;
  }
  return `${baseURL.replace(/\/$/, '')}${path.startsWith('/') ? path : `/${path}`}`;
}

/**
 * Build a URL with query parameters from a plain object.
 *
 * Example:
 *   buildUrl('https://example.com/search', { q: 'playwright', lang: 'en' })
 *   => 'https://example.com/search?q=playwright&lang=en'
 */
export function buildUrl(base: string, params: Record<string, string | number | boolean>): string {
  const url = new URL(base);
  for (const [key, value] of Object.entries(params)) {
    url.searchParams.set(key, String(value));
  }
  return url.toString();
}

/**
 * Wait for all pending network requests to settle.
 * Use this after triggering actions that fire AJAX requests.
 */
export async function waitForNetworkIdle(page: Page, timeout = 10_000): Promise<void> {
  await page.waitForLoadState('networkidle', { timeout });
}

/** Extract the domain (hostname) from a full URL string. */
export function extractDomain(url: string): string {
  try {
    return new URL(url).hostname;
  } catch {
    return '';
  }
}
