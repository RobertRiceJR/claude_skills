# Question Templates by Test Type

Use these question banks during Phase 3 of the skill. Pick only the questions relevant to the file and test type — do not dump every question on the user.

---

## Unit Tests

Target: pure functions, utility helpers, data transformers, validators.

**Scope**
- Should I test only the exported public functions, or internal helpers too?
- Are there pure utility functions that can be tested in isolation without any DOM or network setup?

**Inputs & Outputs**
- What are the valid input ranges or accepted values for each parameter?
- What should the function return for the minimum valid input? The maximum?
- Are there any inputs that should cause the function to throw or return an error sentinel?

**Boundary Conditions**
- What happens with `null`, `undefined`, `""`, `0`, `[]`, `{}`?
- Are there numeric boundaries (min/max values, integer vs float)?
- Does the function handle very large inputs or deeply nested structures?

**Error Handling**
- Which error types should be explicitly tested (`TypeError`, `RangeError`, custom errors)?
- Should I verify the error message text, or just the type?
- Are there async rejection cases to cover?

**Parameterized Coverage**
- Are there multiple input/output pairs that can be expressed as a data table?
- Should I use `test.each` / `for...of` to avoid duplicating test structure?

---

## Integration Tests

Target: service classes, API clients, database interactions, inter-module communication.

**Dependencies**
- Which external services or modules does this code call?
- Should dependencies be real (live integration) or mocked/stubbed?
- Are there existing mock factories or fixtures I should reuse?

**Contract**
- What is the expected request shape sent to the external system?
- What response shape does this code expect back?
- Are there retry or timeout behaviors to test?

**State**
- Does this code read from or write to a shared state (DB, cache, session)?
- Should tests be isolated (each test resets state) or ordered?
- Who is responsible for seeding test data — a beforeAll fixture, a factory, or the test itself?

**Error Paths**
- What should happen when the external service returns a 4xx? A 5xx? A network timeout?
- Are there partial failure scenarios (some items succeed, some fail)?

---

## E2E Tests (Playwright)

Target: full user flows in a real browser, exercising UI + backend together.

**User Flow**
- What is the exact sequence of user actions for the happy path?
- Are there branching flows (logged-in vs anonymous, admin vs standard user)?
- Does the flow require authentication setup (session state, cookie injection)?

**Entry Point**
- What URL does the test start from?
- Is `baseURL` in `playwright.config.ts` already correct, or does it need overriding?
- Should the test navigate directly to a deep URL, or always start from the home page?

**Assertions**
- What is the observable success signal — a URL change, a heading, a toast notification, a network response?
- Are there accessibility assertions needed (ARIA roles, focus management)?
- Should I assert on network requests using `page.waitForResponse`?

**Edge Cases**
- What happens if the user submits an empty form? A form with invalid data?
- Are there loading states, spinners, or skeleton screens that need explicit `waitFor` handling?
- Should I test behavior on mobile viewports or non-Chromium browsers?

**Page Objects**
- Does a Page Object for this page already exist in `tests/pages/`?
- If not, what methods does the new Page Object need (actions + queries)?
- Should it extend `BasePage` (yes, always) and which base methods are reusable?

**Test Data**
- Are there specific search terms, form values, or IDs needed to produce reliable results?
- Should test data be hardcoded or read from a fixture file?

---

## Smoke Tests

Target: the fastest possible sanity check — confirm the critical path works, nothing more.

**Critical Path**
- What is the single most important user action in this feature?
- If only one test could run before a deploy, what would it check?

**Pass/Fail Signal**
- What is the minimal observable signal that tells us the feature is alive?
- Is a successful page load + one visible element enough, or does a key action need to complete?

**Exclusions**
- Explicitly list what smoke tests should NOT cover (edge cases, error paths, non-critical flows).
- Should this smoke suite run on all browsers or just Chromium for speed?
