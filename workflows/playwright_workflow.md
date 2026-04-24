# Playwright MCP Workflow

A repeatable process for UI test automation, web scraping, and AI-driven browser
control using Claude Code + Playwright MCP on public websites.

---

## Architecture

Claude Code reads `.vscode/mcp.json` and spawns the Playwright MCP server as a
subprocess when a VSCode conversation begins. Claude then calls browser tools
autonomously via MCP. The browser runs **headed** (visible) by default.

```
Claude Code (VSCode)
    ↕ MCP protocol (stdio)
@playwright/mcp (npx — no global install needed)
    ↕ Playwright API
Chromium (local, headed by default)
    ↕ HTTP
Public Website
```

---

## Mode 1 — Claude Drives the Browser (MCP Agent Mode)

Use this when you want Claude to autonomously browse, scrape, or interact with
a site as part of a conversation.

### How to Activate

Open VSCode with this workspace and start a new Claude Code conversation.
The MCP server starts automatically. Type a natural-language instruction:

```
Navigate to https://en.wikipedia.org and search for "Playwright testing framework".
Extract the first 5 search results as JSON with title, snippet, and URL.
```

```
Go to https://news.ycombinator.com and get the top 10 story titles and URLs.
Save a screenshot.
```

```
Visit https://quotes.toscrape.com, paginate through all pages,
and collect every quote with its author as a markdown table.
```

### MCP Tool Reference

| Tool | What It Does |
|------|-------------|
| `browser_navigate` | Opens a URL |
| `browser_snapshot` | Reads the full accessibility tree (Claude's "eyes") |
| `browser_click` | Clicks a button, link, or element |
| `browser_fill` | Types into an input field |
| `browser_screenshot` | Captures a PNG of the current view |
| `browser_evaluate` | Runs JavaScript in the browser context |
| `browser_wait_for` | Pauses until a condition is met |
| `browser_press_key` | Keyboard input (Enter, Tab, Escape, etc.) |
| `browser_tab_new` | Opens a new browser tab |
| `browser_network_requests` | Inspects API calls the page is making |
| `browser_console_messages` | Reads browser console output (JSON scraping output) |
| `browser_pdf_save` | Saves the page as a PDF |
| `browser_handle_dialog` | Accepts or dismisses browser dialogs |

Claude reads the `snapshot` (accessibility tree) after each action to decide
what to do next — no hard-coded selectors needed in agent mode.

Session artifacts (screenshots, PDFs) are saved to `reports/playwright-mcp/`.

---

## Mode 2 — Running the Test Suite (CI/CD Mode)

### First-Time Setup

```bash
npm install
npx playwright install chromium firefox webkit
```

### Run Tests

```bash
# All specs across all browsers
npm test

# Chromium only (fastest for local iteration)
npm run test:chromium

# Watch the browser run
npm run test:headed

# Step-by-step with Playwright Inspector
npm run test:debug

# Visual test runner UI
npm run test:ui
```

### View Results

```bash
npm run report
```

HTML report → `reports/playwright-html/`
Screenshots, videos, traces → `reports/playwright-artifacts/`

---

## Mode 3 — Recording New Tests (Codegen)

```bash
npm run codegen https://en.wikipedia.org
```

A browser opens alongside a code generator panel. Every click and input is
recorded as Playwright code. Copy the output into a new spec file and refactor
it into POM format following `tests/specs/search.spec.ts`.

---

## POM Structure

```
tests/
  specs/        ← test spec files — import { test, expect } from '@fixtures/index'
  pages/        ← Page Object classes — only locators and actions here
  fixtures/     ← test.extend() wires Page Objects into test context
  utils/        ← pure helper functions (URL builders, data generators)
```

**Rule:** Specs never contain raw locators. All selectors live in Page Objects.

---

## Adding a New Page Object

### Step 1 — Create the Page Object

`tests/pages/MyNewPage.ts`:

```typescript
import { Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export class MyNewPage extends BasePage {
  protected readonly path = '/target-path';

  private get myButton(): Locator {
    return this.page.getByRole('button', { name: 'Submit' });
  }

  async clickSubmit(): Promise<void> {
    await this.myButton.click();
    await this.waitForLoad('networkidle');
  }

  async getHeadingText(): Promise<string> {
    return this.page.getByRole('heading').first().textContent() ?? '';
  }
}
```

### Step 2 — Register the Fixture

In `tests/fixtures/index.ts`, add to the `PageFixtures` type and extend the
test object with a new fixture block — following the `searchPage` pattern.

### Step 3 — Write the Spec

`tests/specs/my-new.spec.ts`:

```typescript
import { test, expect } from '@fixtures/index';

test('my new page works', async ({ myNewPage }) => {
  await myNewPage.navigate();
  await myNewPage.clickSubmit();
  expect(await myNewPage.getHeadingText()).toBeTruthy();
});
```

---

## Selector Priority (Most Resilient → Least)

1. `getByRole('button', { name: '...' })` — ARIA-based
2. `getByLabel('Email address')` — form inputs by label
3. `getByText('Submit', { exact: true })` — visible text
4. `getByTestId('submit-btn')` — data-testid attribute
5. `locator('css-selector')` — CSS last resort

Never use XPath. Avoid positional selectors (`.nth(0)`) unless unavoidable.

---

## Connecting MCP Agent Mode to Python Research Agents

| Task | Best Tool |
|------|-----------|
| Real-time browser interaction, form-filling | Claude MCP agent mode |
| Structured scraping of page content | `scrape.spec.ts` pattern |
| Web search for cited research reports | `research_agent.py` |
| Legal/city code research | `city_code_agent.py` |
| Browser output → formatted report | MCP scrape → `research_agent.py` |

**Pipeline example:**
1. Claude (MCP mode) scrapes structured JSON from a website
2. JSON saved to `reports/playwright-mcp/`
3. `research_agent.py` wraps the data in a cited markdown report

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| MCP server not starting | Restart VSCode; check `.vscode/mcp.json` syntax |
| Browser not found | `npx playwright install chromium` |
| Permission denied for MCP tool | Check `.claude/settings.local.json` has the tool listed |
| Tests fail on first run | `npm install` then `npx playwright install` |
| Selectors not found | `npm run codegen <url>` to re-record |
| Screenshots not saved | Playwright creates `reports/playwright-artifacts/` automatically |
| Video/trace not recorded | Only recorded on first retry by default; use `--retries=1` to force |
