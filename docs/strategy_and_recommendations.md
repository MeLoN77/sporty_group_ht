# Strategy & Recommendations

## Why these 2 tests were automated

### E2E UI — full happy path bet placement

The complete bet placement journey is the single most critical user flow in the product. It touches every layer — match list rendering, odds selection, bet slip state, stake input, API call, receipt modal, and balance update. A regression anywhere in this chain breaks the core feature entirely.

Automating this as a full E2E test gives us a single executable definition of "the product works". It also catches integration issues between UI and API that unit or API tests alone would miss — for example, balance shown in the UI not matching what the API returned after placement.

Manual execution of this scenario before every release is slow and error-prone. The automation pays for itself on the second run.

### API — stake validation (negative stake / boundary values)

Financial validation logic is the kind of thing that quietly breaks under refactoring. The negative stake bug found during this assignment (BUG-002) is a good example — the API accepted `stake: -5` and credited the account. That class of bug is undetectable from the UI because the UI input field prevents negative values.

API-level validation tests run fast, require no browser, and are stable. They give immediate signal when someone changes validation logic without realising the downstream impact. Given the financial stakes, this is exactly the layer where regression coverage is most valuable.

---

## What was left as manual only and why

**Exploratory around the bet slip UX** — selection replacement behaviour, the "Remove All" button, per-selection X button. These involve interaction sequencing and visual state that is brittle to automate at this stage without a more mature selector strategy. Better tested manually until the UI stabilises.

**Filter functionality** — date range and odds range filters. The calendar widget and slider interact in ways that require careful synchronisation with Selenium. The ROI on automating this now is low given the overall test count required. Worth adding in a follow-up iteration.

**Receipt field-by-field validation** — verifying every field on the receipt modal (Bet ID format, timestamp format, payout precision) is valuable but requires stable data. With a shared test environment and a single user, receipt content varies per run. This is better suited to a dedicated test environment with seeded data.

**Error modal flows** — Rebet and Close button behaviour. Triggering the error modal reliably requires either a 500 from the server or a specific race condition (409). These are environment-dependent and flaky to automate without a mock layer.

---

## Recommendations for scale

**1. Introduce a test environment with controllable state**

The current setup uses a shared live environment with a single user ID. Tests interfere with each other through shared balance — the `reset_balance` fixture mitigates this but is not a real solution. A proper test environment with per-run user provisioning (or at minimum per-suite isolation) would remove this constraint entirely and allow parallel execution.

**2. Add a contract test layer**

The currency bug (BUG-001) and the reset-balance inconsistency note in the Swagger docs both point to API contract drift — the implementation diverges from the spec without anyone catching it. Introducing Pact or a JSON schema validation layer on every API response would make contract violations visible immediately, before they reach a test suite.

**3. Separate fast and slow feedback loops in CI**

Once the suite grows, split execution into two stages. A smoke suite (TC-001, authentication, schema validation) runs on every pull request and must complete in under two minutes. The full regression suite runs nightly or on merge to main. This keeps developer feedback loops fast without sacrificing coverage. The markers (`@pytest.mark.smoke`, `@pytest.mark.regression`) are already in place in this framework to support this split.