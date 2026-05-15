---
name: test-case-questions
description: Read a source file then ask targeted questions before writing any test cases. Use when you need well-scoped, high-quality tests for a specific file or feature. Skips the interview if the user already provides complete specs.
---

# Test Case Questions

## About This Skill

This skill enforces a disciplined test-case creation workflow: read the source code first, ask targeted questions, then generate test cases. It prevents shallow or poorly scoped tests by grounding every decision in the actual code under examination. It is designed for a Test Automation QA Engineer who needs production-quality output fast.

## When to Use

- User says "write tests for X" or "help me test this file"
- New functionality needs coverage and test scope is unclear
- User wants to ensure edge cases and negative paths are not missed
- You are unsure which behaviors are observable vs internal implementation details

## When NOT to Use

- User already provided complete test specs — skip the interview and write the tests directly
- Fixing or running existing tests — use the `playwright-cli` skill instead
- Writing a test strategy or test plan document — this skill produces runnable test cases, not strategy
- The file is a config, type definition, or pure data file with no executable behavior

---

## How to Use This Skill

Work through these four phases in order. Never skip Phase 1.

---

### Phase 1 — Read the File (MANDATORY FIRST STEP)

Before asking any questions or writing any code, read the target file.

1. Use the **Read** tool on the file the user specified
2. If the user said "this file" or was vague, ask for the file path before proceeding
3. While reading, identify and note:
   - Exported functions, classes, or components
   - Each function's inputs, outputs, and return types
   - Observable side effects (DOM changes, API calls, state mutations, file writes)
   - Error paths — thrown exceptions, rejected promises, validation failures
   - Any dependencies or collaborators that may need mocking or fixtures

4. Also run a quick search for existing tests:
   ```
   Glob: tests/specs/*.spec.ts
   Grep: the class or function name across tests/
   ```
   Note which behaviors already have coverage so you don't duplicate them.

---

### Phase 2 — Analyze

Map the file's public surface to a list of candidate testable behaviors:

| Behavior | Type | Priority |
|----------|------|----------|
| Happy path for `functionName(validInput)` | E2E / unit | High |
| Error thrown when `input` is null | unit | Medium |
| UI reflects state change after action | E2E | High |

Use this table as internal context going into Phase 3 — do not show it to the user unless they ask.

Determine which test framework applies:
- Browser/UI flows → Playwright E2E (`tests/specs/*.spec.ts`)
- Pure logic / utility functions → unit (Jest or Vitest if configured)
- Service interactions → integration

---

### Phase 3 — Ask Questions

Use **AskUserQuestion** to ask up to 4 questions at once. Choose only the questions most relevant to what you found in the file. Do not ask questions whose answers are already obvious from the code.

**Question bank — pick what applies:**

**Scope & Type**
- What type of tests should I write? (unit · integration · E2E · smoke · all)
- Should I cover only the public API, or internal helpers too?

**Happy Path**
- What is the expected successful flow for this feature?
- What constitutes a passing result — a return value, a UI change, a network call?

**Edge Cases & Negative Paths**
- Which boundary conditions matter most? (empty input, max length, null, 0, negative numbers)
- Are there known error states or failure modes I should explicitly test?
- Should I test what happens when external dependencies (API, DB) are unavailable?

**Exclusions**
- Is anything explicitly out of scope for this test run?
- Are there flaky or environment-dependent behaviors to skip for now?

**Conventions & Patterns**
- Should I follow the existing Page Object Model pattern in `tests/pages/`?
- Should I add a new Page Object, or extend an existing one?

**Priority**
- Which scenario carries the highest business risk if it breaks?
- Should I start with the happy path or the most critical edge case?

**Test Data**
- Are there specific fixtures, seed data, or mock responses needed?
- Should I use parameterized tests (`for...of` loop pattern) for multiple input variations?

**Browser / Device**
- Any browser or viewport targets beyond the defaults in `playwright.config.ts`?

---

### Phase 4 — Generate Test Cases

**Step 4a — Draft titles first.**

Before writing any code, output a numbered list of test case titles in `describe / test` format:

```
describe('FeatureName')
  1. should [expected behavior] when [condition]
  2. should return null when input is empty
  3. should throw RangeError when value exceeds max
  ...
```

Wait for the user to confirm, trim, or reorder before proceeding to code.

**Step 4b — Write the test code.**

Follow project conventions (see [references/test-patterns.md](references/test-patterns.md)):

- Place new spec files in `tests/specs/<feature>.spec.ts`
- Import `{ test, expect }` from `@fixtures/index` — never from `@playwright/test` directly
- All selectors must live in a Page Object in `tests/pages/` — no raw locators in specs
- To add a new Page Object: import it in `tests/fixtures/index.ts`, add the type to `PageFixtures`, register a fixture block following the `searchPage` pattern
- Use `test.describe` + `test.beforeEach` for shared setup
- Use parameterized `for...of` loops for data-driven cases

**Step 4c — Verify.**

After writing the tests, run them:

```bash
npx playwright test tests/specs/<your-file>.spec.ts
```

Fix any failures before reporting the task complete.

---

## Reference Files

- [Question Templates by Test Type](references/question-templates.md)
- [Project Test Patterns & Conventions](references/test-patterns.md)
