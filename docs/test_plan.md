# Test Plan — Single Bet Placement

## Scope

Covers the single bet placement feature for desktop web. Football pre-match events only.
API and UI layers both in scope. Live betting, accumulators, and mobile are out of scope.

---

## Test scenarios

### TC-001 — Successful single bet placement (happy path)

**Priority:** Critical

**Risk rationale:** Core revenue flow. If a user cannot place a bet end-to-end, the product does not function. Any regression here has direct financial impact.

**Steps:**
1. Navigate to the app with a valid user-id
2. Select a HOME odds button on any upcoming match
3. Enter a valid stake (e.g. €10.00)
4. Click Place Bet
5. Wait for the response to resolve

**Expected result:**
- Button enters "Placing..." loading state
- Success receipt modal appears with correct Bet ID, match, selection, stake, odds, payout, and timestamp
- Balance in header and bet slip decreases by the stake amount
- Closing the receipt clears the bet slip

---

### TC-002 — Stake boundary validation (min and max)

**Priority:** High

**Risk rationale:** Financial boundaries are a regulatory and business requirement. Accepting a stake below €1.00 or above €100.00 exposes the platform to liability. Both the UI and API layers must enforce this independently.

**Steps:**
1. Select any match odds
2. Enter stake €0.99 — attempt to place
3. Reset, enter stake €1.00 — place bet
4. Reset, enter stake €100.00 — place bet
5. Reset, enter stake €100.01 — attempt to place
6. Repeat steps 2–5 via direct API calls (POST /api/place-bet)

**Expected result:**
- €0.99 and €100.01 rejected at both UI and API with clear error messages
- €1.00 and €100.00 accepted at both layers with 200 response

---

### TC-003 — Balance deduction and consistency after bet

**Priority:** Critical

**Risk rationale:** Incorrect balance handling is a financial integrity issue. Balance shown in the UI must match the API state before and after placement. Any discrepancy erodes user trust and causes support issues.

**Steps:**
1. Call GET /api/balance — record balance B1
2. Place a bet with stake S via the UI
3. Call GET /api/balance — record balance B2
4. Check balance displayed in the header and bet slip

**Expected result:**
- B2 == B1 - S (rounded to 2dp)
- Balance in UI header matches B2
- Balance in bet slip matches B2

---

### TC-004 — API authentication enforcement

**Priority:** Critical

**Risk rationale:** All endpoints must reject unauthenticated requests. Missing or empty x-user-id must never allow access to user funds or match data.

**Steps:**
1. Send GET /api/matches with no x-user-id header
2. Send GET /api/balance with no x-user-id header
3. Send POST /api/place-bet with no x-user-id header
4. Send POST /api/place-bet with x-user-id: "" (empty string)

**Expected result:**
- All requests return 401
- Response body contains appropriate error code (missing_user_id or invalid_user_id)

---

### TC-005 — Selection replacement in bet slip

**Priority:** High

**Risk rationale:** The spec states a new odds selection replaces the previous one. If the slip allows stacking selections, users may end up placing unintended bets. This is a UX and business logic risk.

**Steps:**
1. Click HOME odds on Match A — verify bet slip shows Match A HOME
2. Click DRAW odds on Match A — verify bet slip updates to Match A DRAW
3. Click HOME odds on Match B — verify bet slip updates to Match B HOME
4. Click the per-selection X button — verify bet slip is empty

**Expected result:**
- Bet slip always shows exactly one active selection
- Each new click replaces the previous selection immediately
- Removing via X clears the slip and shows the empty state

---

### TC-006 — Receipt data consistency with placement input

**Priority:** High

**Risk rationale:** The receipt is the user's confirmation of what they bet. Any mismatch between what was shown before placement and what appears on the receipt (odds, stake, payout, match) could be a regulatory issue and causes user disputes.

**Steps:**
1. Select a match, note the displayed odds value O
2. Enter stake S, note the displayed potential payout P (should equal S × O)
3. Place the bet
4. On the receipt, verify: Bet ID present, match name correct, selection correct, stake == S, odds == O, payout == P, timestamp present

**Expected result:**
- All receipt fields match what was shown pre-placement
- Payout == stake × odds (rounded to 2dp)
- Timestamp reflects the actual placement time