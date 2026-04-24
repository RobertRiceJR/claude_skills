import { Page, Locator, expect } from '@playwright/test';

/**
 * BasePage — abstract base class for all Page Object Models.
 *
 * Provides shared browser interaction primitives. Every concrete Page Object
 * class must extend BasePage and call super(page) in its constructor.
 *
 * Pattern: Page Objects encapsulate selectors and interactions. Specs never
 * touch raw Playwright locators — they call page object methods only.
 */
export abstract class BasePage {
  protected readonly page: Page;

  /** The stable URL path for this page, relative to baseURL. Override in subclasses. */
  protected abstract readonly path: string;

  constructor(page: Page) {
    this.page = page;
  }

  // ─────────────────────────────────────────────────────────────────
  // Navigation
  // ─────────────────────────────────────────────────────────────────

  /** Navigate to this page's canonical path. Waits for domcontentloaded. */
  async navigate(): Promise<void> {
    await this.page.goto(this.path, { waitUntil: 'domcontentloaded' });
  }

  /** Navigate to an arbitrary URL. Use for deep-linking into a specific page state. */
  async navigateTo(url: string): Promise<void> {
    await this.page.goto(url, { waitUntil: 'domcontentloaded' });
  }

  // ─────────────────────────────────────────────────────────────────
  // Waits
  // ─────────────────────────────────────────────────────────────────

  /** Wait for the page to reach the given load state. */
  async waitForLoad(state: 'load' | 'domcontentloaded' | 'networkidle' = 'networkidle'): Promise<void> {
    await this.page.waitForLoadState(state);
  }

  /** Wait for a locator to be visible before proceeding. */
  async waitForVisible(locator: Locator, timeout = 10_000): Promise<void> {
    await locator.waitFor({ state: 'visible', timeout });
  }

  // ─────────────────────────────────────────────────────────────────
  // Page metadata
  // ─────────────────────────────────────────────────────────────────

  async getTitle(): Promise<string> {
    return this.page.title();
  }

  async getUrl(): Promise<string> {
    return this.page.url();
  }

  // ─────────────────────────────────────────────────────────────────
  // Screenshots
  // ─────────────────────────────────────────────────────────────────

  /** Take a named screenshot saved to reports/playwright-artifacts. */
  async screenshot(name: string): Promise<Buffer> {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    return this.page.screenshot({
      path: `reports/playwright-artifacts/${name}-${timestamp}.png`,
      fullPage: false,
    });
  }

  async screenshotFullPage(name: string): Promise<Buffer> {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    return this.page.screenshot({
      path: `reports/playwright-artifacts/${name}-full-${timestamp}.png`,
      fullPage: true,
    });
  }

  // ─────────────────────────────────────────────────────────────────
  // Assertions
  // ─────────────────────────────────────────────────────────────────

  async assertUrlContains(substring: string): Promise<void> {
    await expect(this.page).toHaveURL(new RegExp(substring));
  }

  async assertTitle(expected: string | RegExp): Promise<void> {
    await expect(this.page).toHaveTitle(expected);
  }
}
