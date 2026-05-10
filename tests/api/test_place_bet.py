import allure
import pytest
import requests as req

from core.models.bet import ErrorResponse, PlaceBetResponse
from core.test_data.bet_payloads import (
    EMPTY_MATCH_ID,
    INVALID_MATCH_ID,
    INVALID_SELECTION,
    STAKE_ABOVE_MAX,
    STAKE_BELOW_MIN,
    STAKE_INVALID_PRECISION,
    STAKE_MAX,
    STAKE_MIN,
    STAKE_NEGATIVE,
    STAKE_STRING,
    STAKE_ZERO,
    VALID_MATCH_ID,
    VALID_SELECTION,
    VALID_STAKE,
)
from core.utils import Utils


@pytest.mark.api
@pytest.mark.positive
@allure.feature("Place Bet API")
@allure.story("Happy path")
class TestPlaceBetHappyPath:
    @allure.title("Successful bet placement returns 200 with valid schema")
    @allure.description("Valid payload must return 200 and a fully populated response body.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_place_bet_returns_200(self, bet_client, reset_balance):
        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step("Assert status code is 200"):
            assert response.status_code == 200

        with allure.step("Assert response schema and core field values"):
            data = PlaceBetResponse(**response.json())
            assert data.matchId == VALID_MATCH_ID
            assert data.selection == VALID_SELECTION
            assert data.stake == VALID_STAKE

        with allure.step("Assert currency is EUR [BUG: API returns USD instead of EUR]"):
            assert data.currency == "EUR", (
                f"BUG: place-bet response returns currency='{data.currency}' "
                f"but spec requires 'EUR'"
            )

    @allure.title("Payout equals stake - odds from match catalog")
    @allure.description("Response payout must match the formula: stake - odds, rounded to 2dp.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_place_bet_payout_calculation(self, bet_client, matches_client, reset_balance):
        matches = matches_client.get_matches().json()
        match = next(m for m in matches if m["id"] == VALID_MATCH_ID)
        odds = match["odds"]["home"]

        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step(f"Assert payout equals {VALID_STAKE} - {odds}"):
            data = PlaceBetResponse(**response.json())
            expected_payout = Utils.calculate_payout(VALID_STAKE, odds)
            assert data.payout == expected_payout

    @allure.title("Balance is deducted by stake amount after bet")
    @allure.description("User balance must decrease by exactly the stake value.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_place_bet_balance_deducted(self, bet_client, balance_client, reset_balance):
        balance_before = balance_client.get_balance().json()["balance"]

        bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step(f"Assert balance decreased by {VALID_STAKE}"):
            balance_after = balance_client.get_balance().json()["balance"]
            assert round(balance_before - balance_after, 2) == VALID_STAKE

    @allure.title("All selections HOME / DRAW / AWAY are accepted")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("selection", ["HOME", "DRAW", "AWAY"])
    def test_place_bet_all_selections(self, bet_client, reset_balance, selection):
        response = bet_client.place_bet(VALID_MATCH_ID, selection, VALID_STAKE)

        with allure.step(f"Assert selection '{selection}' returns 200"):
            assert response.status_code == 200
            assert response.json()["selection"] == selection

    @allure.title("Boundary stakes are accepted")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.boundary
    @pytest.mark.parametrize("stake", [STAKE_MIN, STAKE_MAX])
    def test_place_bet_boundary_stakes(self, bet_client, reset_balance, stake):
        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, stake)

        with allure.step(f"Assert stake {stake} returns 200"):
            assert response.status_code == 200


@pytest.mark.api
@pytest.mark.negative
@allure.feature("Place Bet API")
@allure.story("Validation and error handling")
class TestPlaceBetValidation:
    @allure.title("Missing x-user-id header returns 401")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_missing_user_id_returns_401(self, base_url):
        from core.api_clients.bet_client import BetClient

        client = BetClient(base_url=base_url, user_id="")
        client.session.headers.pop("x-user-id", None)
        response = client.place_bet(VALID_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step("Assert status code is 401"):
            assert response.status_code == 401

    @allure.title("Non-existent matchId returns 422 invalid_match")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_match_id_returns_422(self, bet_client, reset_balance):
        response = bet_client.place_bet(INVALID_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step("Assert 422 with error code invalid_match"):
            assert response.status_code == 422
            error = ErrorResponse(**response.json())
            assert error.error == "invalid_match"

    @allure.title("Empty matchId returns 422 invalid_match_id")
    @allure.severity(allure.severity_level.NORMAL)
    def test_empty_match_id_returns_422(self, bet_client, reset_balance):
        response = bet_client.place_bet(EMPTY_MATCH_ID, VALID_SELECTION, VALID_STAKE)

        with allure.step("Assert 422 with error code invalid_match_id"):
            assert response.status_code == 422
            error = ErrorResponse(**response.json())
            assert error.error == "invalid_match_id"

    @allure.title("Invalid selection value returns 422 invalid_selection")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_selection_returns_422(self, bet_client, reset_balance):
        response = bet_client.place_bet(VALID_MATCH_ID, INVALID_SELECTION, VALID_STAKE)

        with allure.step("Assert 422 with error code invalid_selection"):
            assert response.status_code == 422
            error = ErrorResponse(**response.json())
            assert error.error == "invalid_selection"

    @allure.title("Stake outside valid range returns 422")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.boundary
    @pytest.mark.parametrize(
        "stake,expected_error",
        [
            (STAKE_BELOW_MIN, "invalid_stake_min"),
            (STAKE_ABOVE_MAX, "invalid_stake_max"),
            (STAKE_ZERO, "invalid_stake_min"),
        ],
    )
    def test_invalid_stake_range_returns_422(
        self, bet_client, reset_balance, stake, expected_error
    ):
        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, stake)

        with allure.step(f"Assert 422 with error code {expected_error}"):
            assert response.status_code == 422
            error = ErrorResponse(**response.json())
            assert error.error == expected_error

    @allure.title("[BUG] Negative stake returns 200 instead of 422")
    @allure.description(
        "BUG-003: API accepts negative stake and processes bet with negative payout. "
        "Spec requires stake >= 1.00. Expected: 422 invalid_stake_min. Actual: 200."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.xfail(reason="BUG-003: API accepts negative stake, returns 200 instead of 422")
    def test_negative_stake_should_return_422(self, bet_client, reset_balance):
        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, STAKE_NEGATIVE)

        with allure.step("Assert 422 — negative stake must be rejected"):
            assert response.status_code == 422

    @allure.title("Stake with more than 2 decimal places returns 422")
    @allure.severity(allure.severity_level.NORMAL)
    def test_stake_invalid_precision_returns_422(self, bet_client, reset_balance):
        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, STAKE_INVALID_PRECISION)

        with allure.step("Assert 422 with error code invalid_stake_precision"):
            assert response.status_code == 422
            error = ErrorResponse(**response.json())
            assert error.error == "invalid_stake_precision"

    @allure.title("Non-numeric stake returns 422")
    @allure.severity(allure.severity_level.NORMAL)
    def test_stake_as_string_returns_422(self, bet_client, reset_balance):
        response = bet_client.place_bet_raw(
            {
                "matchId": VALID_MATCH_ID,
                "selection": VALID_SELECTION,
                "stake": STAKE_STRING,
            }
        )

        with allure.step("Assert status code is 422"):
            assert response.status_code == 422

    @allure.title("[BUG] Malformed JSON returns 500 instead of 400")
    @allure.description(
        "BUG-004: API returns 500 Internal Server Error for malformed JSON body. "
        "Spec requires 400. Server should handle parse errors gracefully."
    )
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="BUG-004: malformed JSON causes 500 instead of 400")
    def test_malformed_json_returns_400(self, base_url, user_id):
        response = req.post(
            f"{base_url}/api/place-bet",
            data="not-json",
            headers={"x-user-id": user_id, "Content-Type": "application/json"},
        )

        with allure.step("Assert status code is 400"):
            assert response.status_code == 400

    @allure.title("[BUG] GET /api/place-bet returns 200 instead of 405")
    @allure.description(
        "BUG-005: GET method on /api/place-bet returns 200 instead of 405. "
        "Spec requires method-not-allowed response for unsupported HTTP methods."
    )
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="BUG-005: GET /api/place-bet returns 200 instead of 405")
    def test_wrong_http_method_returns_405(self, base_url, user_id):
        response = req.get(
            f"{base_url}/api/place-bet",
            headers={"x-user-id": user_id},
        )

        with allure.step("Assert status code is 405"):
            assert response.status_code == 405

    @allure.title("Stake exceeding available balance returns 422")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_stake_exceeds_balance_returns_422(self, bet_client, balance_client, reset_balance):
        balance = balance_client.get_balance().json()["balance"]
        over_balance_stake = round(balance + 1.00, 2)

        if over_balance_stake > 100.00:
            pytest.skip("Balance too high to test insufficient funds within stake max")

        response = bet_client.place_bet(VALID_MATCH_ID, VALID_SELECTION, over_balance_stake)

        with allure.step("Assert status code is 422"):
            assert response.status_code == 422
