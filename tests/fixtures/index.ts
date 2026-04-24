import { test as base, expect } from '@playwright/test';
import { SearchPage } from '@pages/SearchPage';

/**
 * Fixtures — custom test context that pre-instantiates Page Objects.
 *
 * Usage in specs:
 *   import { test, expect } from '@fixtures/index';
 *   test('example', async ({ searchPage }) => { ... });
 *
 * Specs never call `new SearchPage(page)` directly — the fixture handles it.
 * To add a new Page Object: import it here, add its type to PageFixtures,
 * and register a fixture block following the searchPage pattern.
 */

type PageFixtures = {
  searchPage: SearchPage;
};

export const test = base.extend<PageFixtures>({
  searchPage: async ({ page }, use) => {
    const searchPage = new SearchPage(page);
    await use(searchPage);
    // Playwright closes the page automatically after each test
  },
});

// Re-export expect so specs only need one import
export { expect };
