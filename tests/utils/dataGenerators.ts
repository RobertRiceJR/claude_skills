/**
 * Data Generators — factory functions for test data.
 * All functions are pure: no side effects, no Playwright dependencies.
 */

/** Generate a random alphanumeric string of the given length. */
export function randomString(length = 8): string {
  const chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
  return Array.from({ length }, () => chars[Math.floor(Math.random() * chars.length)]).join('');
}

/**
 * Convert a plain string to a URL-safe slug.
 * Example: 'Hello World!' => 'hello-world'
 */
export function slug(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_]+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '');
}

/**
 * Return a date string in YYYY-MM-DD format.
 * Optionally offset by N days (positive = future, negative = past).
 */
export function dateString(offsetDays = 0): string {
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  return d.toISOString().split('T')[0];
}

/**
 * Return a compact ISO timestamp safe for use in filenames.
 * Example: '2026-04-11T14-30-00'
 */
export function timestamp(): string {
  return new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
}
