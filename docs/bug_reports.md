# Bug Reports — Single Bet Placement

Bugs found during manual execution of TC-001 through TC-006 and exploratory testing of the bet placement flow.

---

## BUG-001 — place-bet response returns currency USD instead of EUR

**Severity:** High

**Reproduction steps:**
1. POST /api/place-bet with a valid payload (valid matchId, selection, stake)
2. Inspect the response body

**Expected result:**
```json
{ "currency": "EUR" }
```

**Actual result:**
```json
{ "currency": "USD" }
```

**Business impact:** Currency displayed on the receipt will be wrong. A user who placed a bet in euros sees USD on their confirmation. This is a regulatory and trust issue — receipts must accurately reflect the currency of the transaction. The balance endpoint and reset-balance both correctly return EUR, making this an inconsistency specific to the place-bet response.

---

## BUG-002 — Negative stake is accepted and processed as a valid bet

**Severity:** Critical

**Reproduction steps:**
1. POST /api/place-bet with payload:
```json
{ "matchId": "bundesliga-dortmund-leverkusen-2026-05-13", "selection": "HOME", "stake": -5 }
```
2. Inspect response

**Expected result:** 422 with error code `invalid_stake_min`

**Actual result:** 200 — bet placed successfully with `stake: -5` and `payout: -11.75`. Balance increases by 5 instead of decreasing.

**Business impact:** A user or automated client can submit a negative stake and effectively credit their account. This is a critical financial integrity bug — it bypasses all stake validation and can be exploited to inflate balance without spending funds.

---

## BUG-003 — Malformed JSON body returns 500 instead of 400

**Severity:** High

**Reproduction steps:**
1. POST /api/place-bet with body `not-json` and header `Content-Type: application/json`
2. Inspect response

**Expected result:** 400 with error code `invalid_json`

**Actual result:** 500 Internal Server Error

**Business impact:** The API is crashing on a simple parse error rather than handling it gracefully. Any client sending a malformed request (misconfigured integration, network corruption) gets an unhandled server exception. Spec explicitly defines 400 as the expected response for malformed payloads.

---

## BUG-004 — GET /api/place-bet returns 200 instead of 405

**Severity:** Medium

**Reproduction steps:**
1. Send GET /api/place-bet with a valid x-user-id header
2. Inspect response

**Expected result:** 405 Method Not Allowed

**Actual result:** 200 with an empty response body `[]`

**Business impact:** The endpoint silently accepts an unsupported HTTP method and returns success. This indicates the route is not protected against method misuse, which could mask integration errors and misleads API consumers about what the endpoint supports.

---

## BUG-005 — Match list displays PAST events alongside UPCOMING ones

**Severity:** Medium

**Reproduction steps:**
1. Navigate to the app
2. Observe the match list — note the PAST badge on the majority of displayed matches

**Expected result:** Only upcoming/pre-match events displayed. Spec states "Upcoming/Pre-match events only".

**Actual result:** The majority of matches shown have a PAST badge with dates ranging from February to early May 2026. Odds buttons remain active on these past events.

**Business impact:** Users can select odds and attempt to place bets on matches that have already been played. While the API may ultimately reject such bets, the UI should not be presenting past events as selectable. This degrades trust and creates a confusing experience.

---

## Exploratory note — reset-balance response inconsistency

During testing the Swagger docs contained this note: *"response payload may differ from persisted balance"*. Verified during test runs — the reset-balance response consistently returns `balance: 125.5` and `currency: EUR`, which matched the persisted state in all runs. No active bug filed but worth monitoring — the spec comment implies this was known to be unreliable at some point.