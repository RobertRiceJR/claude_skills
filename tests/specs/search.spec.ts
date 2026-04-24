/**
 * search.spec.ts — Demonstration of the Page Object Model pattern.
 *
 * Imports the custom fixture (not @playwright/test directly) to get
 * the pre-instantiated SearchPage injected as `searchPage`.
 *
 * Pattern:
 * - Fixtures provide Page Objects — no `new SearchPage(page)` in specs
 * - Specs call Page Object methods only — no raw locators here
 * - Assertions use Playwright expect or wrapped BasePage methods
 */

import { test, expect } from '@fixtures/index';

test.describe('Wikipedia Search — Page Object Model', () => {

  test.beforeEach(async ({ searchPage }) => {
    await searchPage.navigate();
  });

  test('should display search results for a valid query', async ({ searchPage }) => {
    await searchPage.search('Playwright automation');

    const count = await searchPage.getResultCount();
    expect(count).toBeGreaterThan(0);
  });

  test('first result should have a title, snippet, and URL', async ({ searchPage }) => {
    await searchPage.search('TypeScript programming language');

    const firstResult = await searchPage.getFirstResult();
    expect(firstResult).not.toBeNull();
    expect(firstResult!.title).toBeTruthy();
    expect(firstResult!.snippet).toBeTruthy();
    expect(firstResult!.url).toContain('wikipedia.org');
  });

  test('should navigate to result page on click', async ({ searchPage }) => {
    await searchPage.search('Node.js');
    await searchPage.clickFirstResult();

    await searchPage.assertUrlContains('wiki');
  });

  test('should support keyboard-driven search via Enter key', async ({ searchPage }) => {
    await searchPage.searchViaEnter('test automation');

    const count = await searchPage.getResultCount();
    expect(count).toBeGreaterThan(0);
  });

  test('page title should reflect the search context', async ({ searchPage }) => {
    await searchPage.search('selenium webdriver');

    const title = await searchPage.getTitle();
    expect(title.toLowerCase()).toContain('search');
  });

  test('getResults returns structured data with title, snippet, and URL', async ({ searchPage }) => {
    await searchPage.search('model context protocol');

    const results = await searchPage.getResults();
    expect(results.length).toBeGreaterThan(0);

    for (const result of results.slice(0, 3)) {
      expect(result.title).toBeTruthy();
      expect(result.url).toContain('wikipedia.org');
    }
  });

});

test.describe('Wikipedia Search — Parameterized Queries', () => {

  const topics = [
    'model context protocol',
    'browser automation',
    'web scraping ethics',
  ];

  for (const topic of topics) {
    test(`search returns results for: "${topic}"`, async ({ searchPage }) => {
      await searchPage.navigate();
      await searchPage.search(topic);

      const count = await searchPage.getResultCount();
      expect(count).toBeGreaterThan(0);
    });
  }

});
