# Project Test Patterns & Conventions

Authoritative reference for this project's Playwright/TypeScript test structure. Generated test code must follow these patterns exactly so it integrates without modification.

---

## Directory Layout

```
tests/
├── fixtures/
│   └── index.ts          ← custom test context — ALWAYS import from here
├── pages/
│   ├── BasePage.ts        ← base class all Page Objects extend
│   └── SearchPage.ts      ← example Page Object
├── specs/
│   ├── search.spec.ts     ← example spec using Page Object Model
│   └── scrape.spec.ts
└── utils/
    ├── dataGenerators.ts
    └── urlHelpers.ts
```

---

## Import Rule — Most Important Convention

**Always** import `test` and `expect` from `@fixtures/index`, never from `@playwright/test`:

```typescript
// CORRECT
import { test, expect } from '@fixtures/index';

// WRONG — do not do this in spec files
import { test, expect } from '@playwright/test';
```

The custom fixture extends Playwright's base `test` object to inject pre-instantiated Page Objects. Using the raw import bypasses this and breaks the fixture system.

---

## Spec File Structure

```typescript
import { test, expect } from '@fixtures/index';

test.describe('FeatureName — Brief Context', () => {

  test.beforeEach(async ({ featurePage }) => {
    await featurePage.navigate();
  });

  test('should [expected outcome] when [condition]', async ({ featurePage }) => {
    await featurePage.someAction('input');
    const result = await featurePage.getSomeValue();
    expect(result).toBe('expected');
  });

});
```

**Naming:**
- File: `tests/specs/<feature>.spec.ts`
- Describe block: `'FeatureName — Context'`
- Test title: `'should [verb] [expected outcome] when [condition]'`

---

## No Raw Locators in Specs

All CSS selectors, ARIA queries, and element references must live in Page Objects.

```typescript
// CORRECT — call a Page Object method
await featurePage.search('playwright');

// WRONG — raw locator in a spec
await page.locator('#searchInput').fill('playwright');
```

If you need a new interaction that no existing method covers, add the method to the Page Object first, then call it from the spec.

---

## Page Object Pattern

```typescript
import { Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export class FeaturePage extends BasePage {
  protected readonly path = '/feature-path';

  // Private locator getters — never exposed to specs
  private get primaryButton(): Locator {
    return this.page.locator('button[data-testid="primary"]');
  }

  // Public action methods
  async clickPrimary(): Promise<void> {
    await this.waitForVisible(this.primaryButton);
    await this.primaryButton.click();
    await this.waitForLoad('domcontentloaded');
  }

  // Public query methods — return data, not locators
  async getHeadingText(): Promise<string> {
    return (await this.page.locator('h1').textContent()) ?? '';
  }
}
```

**Rules:**
- All locators are private getters
- Action methods are `async`, return `Promise<void>`
- Query methods are `async`, return typed data (string, number, boolean, interface)
- Never return a `Locator` from a public method
- File name: `tests/pages/<Feature>Page.ts`
- Class name: `<Feature>Page`

---

## Registering a New Page Object in Fixtures

Edit `tests/fixtures/index.ts` — three changes required:

```typescript
import { test as base, expect } from '@playwright/test';
import { SearchPage } from '@pages/SearchPage';
import { FeaturePage } from '@pages/FeaturePage';  // 1. Add import

type PageFixtures = {
  searchPage: SearchPage;
  featurePage: FeaturePage;  // 2. Add to type
};

export const test = base.extend<PageFixtures>({
  searchPage: async ({ page }, use) => {
    const searchPage = new SearchPage(page);
    await use(searchPage);
  },
  featurePage: async ({ page }, use) => {  // 3. Register fixture
    const featurePage = new FeaturePage(page);
    await use(featurePage);
  },
});

export { expect };
```

---

## Parameterized Tests

Use a `for...of` loop inside a `describe` block for data-driven cases:

```typescript
test.describe('FeatureName — Parameterized', () => {
  const inputs = ['value one', 'value two', 'value three'];

  for (const input of inputs) {
    test(`should handle: "${input}"`, async ({ featurePage }) => {
      await featurePage.navigate();
      await featurePage.performAction(input);
      const count = await featurePage.getResultCount();
      expect(count).toBeGreaterThan(0);
    });
  }
});
```

---

## Playwright Configuration

Key settings from `playwright.config.ts`:

| Setting | Value |
|---------|-------|
| Test directory | `./tests/specs` |
| Base URL | `https://en.wikipedia.org` (override per project) |
| Browser projects | chromium, firefox, webkit, mobile-chrome |
| Retries | 0 (local), configurable in CI |
| Reporter | HTML + list |

To override `baseURL` for a specific test:
```typescript
test.use({ baseURL: 'https://your-app.example.com' });
```

---

## Running Tests

```bash
# All tests
npx playwright test

# Specific spec file
npx playwright test tests/specs/search.spec.ts

# Specific browser
npx playwright test --project=chromium

# Headed mode (visible browser)
npx playwright test --headed

# Debug mode (step through)
npx playwright test --debug
```

---

## BasePage Utilities

`BasePage` provides these reusable methods — use them in Page Objects instead of raw Playwright calls:

- `navigate()` — goes to `baseURL + this.path`
- `waitForVisible(locator)` — waits for element visibility
- `waitForLoad(state)` — waits for `domcontentloaded` or `networkidle`
- `assertUrlContains(substring)` — asserts current URL contains the string
- `getTitle()` — returns the page `<title>` text
