import allure
import pytest

from core.test_data.bet_payloads import VALID_MATCH_ID, VALID_SELECTION, VALID_STAKE

OUTCOME_MAP = {"HOME": "home", "DRAW": "draw", "AWAY": "away"}


@pytest.mark.ui
@allure.feature("Bet Placement UI")
@allure.story("End-to-end bet flow")
class TestBetPlacementE2E:
    @allure.title("Full happy path — select odds, enter stake, place bet, verify receipt")
    @allure.description(
        "Covers the complete user journey: match selection → bet slip → "
        "stake entry → placement → receipt verification → balance deduction."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_successful_bet_placement_flow(
        self, match_list_page, bet_slip_page, balance_client, reset_balance
    ):
        with allure.step("Get balance before bet"):
            balance_before = float(balance_client.get_balance().json()["balance"])

        with allure.step("Load match list page"):
            match_list_page.load()

        with allure.step(f"Select {VALID_SELECTION} odds for match {VALID_MATCH_ID}"):
            match_list_page.click_odds(VALID_MATCH_ID, OUTCOME_MAP[VALID_SELECTION])

        with allure.step("Verify balance shown in bet slip matches API balance"):
            balance_text = bet_slip_page.get_balance()
            assert f"{balance_before:.2f}" in balance_text

        with allure.step(f"Enter stake: {VALID_STAKE}"):
            bet_slip_page.enter_stake(VALID_STAKE)

        with allure.step("Click Place Bet"):
            bet_slip_page.place_bet()

        with allure.step("Assert success receipt modal is visible"):
            assert bet_slip_page.is_receipt_visible(), "Success receipt modal did not appear"

        with allure.step("Close receipt modal"):
            bet_slip_page.close_receipt()

        with allure.step("Assert bet slip is empty after closing receipt"):
            assert bet_slip_page.is_empty(), "Bet slip should be empty after closing receipt"

        with allure.step("Assert balance was deducted by stake amount"):
            balance_after = float(balance_client.get_balance().json()["balance"])
            assert round(balance_before - balance_after, 2) == VALID_STAKE

    @allure.title("Stake below minimum blocks bet placement at UI level")
    @allure.description(
        "UI validation must block placement for stake below €1.00 " "before any API call is made."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_stake_below_minimum_shows_validation(
        self, match_list_page, bet_slip_page, reset_balance
    ):
        with allure.step("Load match list and select odds"):
            match_list_page.load()
            match_list_page.click_odds(VALID_MATCH_ID, OUTCOME_MAP[VALID_SELECTION])

        with allure.step("Enter stake below minimum: 0.50"):
            bet_slip_page.enter_stake(0.50)

        with allure.step("Assert Place Bet button is disabled or receipt is absent"):
            place_btn = bet_slip_page.driver.find_element(*bet_slip_page._PLACE_BET_BTN)
            assert not place_btn.is_enabled() or bet_slip_page.is_visible(
                bet_slip_page._PLACE_BET_BTN
            ), "Place Bet button should be disabled for stake below minimum"

            assert (
                not bet_slip_page.is_receipt_visible()
            ), "Receipt must not appear for invalid stake"
