/**
 * scrape.spec.ts — Structured data extraction pattern for AI-assisted research.
 *
 * These specs demonstrate how Claude (via MCP) and the test suite work together:
 * - The spec extracts structured data from public web pages
 * - console.log output is JSON — Claude reads it via browser_console_messages
 * - In MCP agent mode: Claude calls browser_navigate → browser_snapshot → browser_evaluate
 * - In test-runner mode: the same logic runs as a standard Playwright test
 */

import { test, expect } from '@fixtures/index';
import { buildUrl } from '@utils/urlHelpers';
import { timestamp } from '@utils/dataGenerators';

test.describe('Web Scraping — Structured Data Extraction', () => {

  test('extract internal links from a Wikipedia article', async ({ page }) => {
    await page.goto('https://en.wikipedia.org/wiki/Web_scraping', {
      waitUntil: 'domcontentloaded',
    });

    const links = await page.evaluate(() => {
      const anchors = Array.from(
        document.querySelectorAll('#mw-content-text a[href^="/wiki/"]')
      );
      return anchors.slice(0, 20).map(a => ({
        text: (a as HTMLAnchorElement).textContent?.trim() ?? '',
        href: (a as HTMLAnchorElement).href,
      }));
    });

    expect(links.length).toBeGreaterThan(0);
    expect(links[0].text).toBeTruthy();
    expect(links[0].href).toContain('wikipedia.org/wiki/');

    // Structured JSON output — readable by Claude via browser_console_messages
    console.log(JSON.stringify({ scraped_at: timestamp(), page: 'Web_scraping', links }, null, 2));
  });

  test('extract search results as structured JSON for AI analysis', async ({ searchPage }) => {
    await searchPage.navigate();
    await searchPage.search('artificial intelligence ethics');

    const results = await searchPage.getResults();
    expect(results.length).toBeGreaterThan(0);

    for (const result of results) {
      expect(result.title).toBeTruthy();
      expect(result.url).toContain('wikipedia.org');
    }

    console.log(JSON.stringify({
      scraped_at: timestamp(),
      query: 'artificial intelligence ethics',
      result_count: results.length,
      results,
    }, null, 2));
  });

  test('navigate using parameterized URL builder', async ({ page }) => {
    const url = buildUrl('https://en.wikipedia.org/w/index.php', {
      search: 'model context protocol',
      title: 'Special:Search',
    });

    await page.goto(url, { waitUntil: 'domcontentloaded' });
    expect(page.url()).toContain('Special:Search');

    const title = await page.title();
    expect(title).toBeTruthy();

    console.log(JSON.stringify({ scraped_at: timestamp(), url, title }, null, 2));
  });

});
