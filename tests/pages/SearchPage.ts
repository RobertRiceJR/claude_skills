import { Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export interface SearchResult {
  title: string;
  snippet: string;
  url: string;
}

/**
 * SearchPage — Page Object for Wikipedia's search experience.
 *
 * Target: https://en.wikipedia.org
 *
 * All selectors are isolated here. If Wikipedia changes its markup,
 * only this file needs updating — specs remain untouched.
 */
export class SearchPage extends BasePage {
  protected readonly path = '/';

  // ─── Locators ─────────────────────────────────────────────────────

  private get searchInput(): Locator {
    return this.page.locator('#searchInput, input[name="search"]').first();
  }

  private get searchButton(): Locator {
    return this.page.locator('button[type="submit"]').first();
  }

  private get searchResultHeadings(): Locator {
    return this.page.locator('.mw-search-result-heading');
  }

  private get searchResultItems(): Locator {
    return this.page.locator('.mw-search-results .mw-search-result');
  }

  private get noResultsMessage(): Locator {
    return this.page.locator('.mw-search-nonefound, .searchresults p').first();
  }

  // ─── Actions ──────────────────────────────────────────────────────

  /** Type a query into the search box and submit via button click. */
  async search(query: string): Promise<void> {
    await this.waitForVisible(this.searchInput);
    await this.searchInput.clear();
    await this.searchInput.fill(query);
    await this.searchButton.click();
    await this.waitForLoad('domcontentloaded');
  }

  /** Search using keyboard Enter — tests keyboard-driven UX flows. */
  async searchViaEnter(query: string): Promise<void> {
    await this.waitForVisible(this.searchInput);
    await this.searchInput.clear();
    await this.searchInput.fill(query);
    await this.searchInput.press('Enter');
    await this.waitForLoad('domcontentloaded');
  }

  /** Click the first search result title and return its href. */
  async clickFirstResult(): Promise<string> {
    const firstHeading = this.searchResultHeadings.first();
    await this.waitForVisible(firstHeading);
    const link = firstHeading.locator('a').first();
    const href = await link.getAttribute('href') ?? '';
    await link.click();
    await this.waitForLoad('domcontentloaded');
    return href;
  }

  // ─── Queries ──────────────────────────────────────────────────────

  /** Returns the count of results shown on the current results page. */
  async getResultCount(): Promise<number> {
    return this.searchResultItems.count();
  }

  /** Returns structured data for all visible results — useful for AI scraping workflows. */
  async getResults(): Promise<SearchResult[]> {
    const count = await this.searchResultItems.count();
    const results: SearchResult[] = [];

    for (let i = 0; i < count; i++) {
      const item = this.searchResultItems.nth(i);
      const titleEl = item.locator('.mw-search-result-heading a').first();
      const snippetEl = item.locator('.searchresult').first();

      const title = await titleEl.textContent() ?? '';
      const snippet = await snippetEl.textContent() ?? '';
      const url = await titleEl.getAttribute('href') ?? '';

      results.push({
        title: title.trim(),
        snippet: snippet.trim(),
        url: url.startsWith('http') ? url : `https://en.wikipedia.org${url}`,
      });
    }

    return results;
  }

  /** Returns just the first result — convenience method for quick assertions. */
  async getFirstResult(): Promise<SearchResult | null> {
    const results = await this.getResults();
    return results.length > 0 ? results[0] : null;
  }

  /** Returns true when the "no results" message is visible. */
  async hasNoResults(): Promise<boolean> {
    return this.noResultsMessage.isVisible();
  }
}
