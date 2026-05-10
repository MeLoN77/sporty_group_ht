from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from core.ui_module.base_page import BasePage


class BetSlipPage(BasePage):
    _BALANCE = (By.ID, "bet-slip-balance")
    _STAKE_INPUT = (By.CSS_SELECTOR, "#bet-slip input[type='number']")
    _PLACE_BET_BTN = (By.CSS_SELECTOR, "#bet-slip button.primaryBtn")
    _REMOVE_ALL_BTN = (By.CSS_SELECTOR, "#bet-slip .removeAllBtn")
    _RECEIPT_MODAL = (By.CSS_SELECTOR, ".receiptModal, [id*='receipt'], [class*='receipt']")
    _ERROR_MODAL = (By.CSS_SELECTOR, "[class*='errorModal'], [class*='error-modal']")
    _REBET_BTN = (By.CSS_SELECTOR, "[class*='rebetBtn'], button.primaryBtn")
    _CLOSE_BTN = (By.CSS_SELECTOR, "[class*='closeBtn'], button.ghostBtn")
    _BET_SLIP_EMPTY = (By.CSS_SELECTOR, ".betSlipBodyEmpty")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    def get_balance(self) -> str:
        return self.get_text(self._BALANCE)

    def enter_stake(self, amount: float) -> None:
        field = self.find_clickable(self._STAKE_INPUT)
        field.clear()
        field.send_keys(str(amount))

    def place_bet(self) -> None:
        self.click(self._PLACE_BET_BTN)

    def is_receipt_visible(self) -> bool:
        return self.is_visible(self._RECEIPT_MODAL)

    def is_error_visible(self) -> bool:
        return self.is_visible(self._ERROR_MODAL)

    def is_empty(self) -> bool:
        return self.is_visible(self._BET_SLIP_EMPTY)

    def close_receipt(self) -> None:
        self.click(self._CLOSE_BTN)

    def click_rebet(self) -> None:
        self.click(self._REBET_BTN)
