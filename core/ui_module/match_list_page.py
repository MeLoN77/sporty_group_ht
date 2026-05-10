from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from core.ui_module.base_page import BasePage


class MatchListPage(BasePage):
    _URL_TEMPLATE = "{base_url}/?user-id={user_id}"

    _MATCH_COUNT = (By.ID, "match-list-count")
    _MATCH_LIST = (By.ID, "match-list")

    def __init__(self, driver: WebDriver, base_url: str, user_id: str) -> None:
        super().__init__(driver)
        self._url = self._URL_TEMPLATE.format(base_url=base_url, user_id=user_id)

    def load(self) -> "MatchListPage":
        self.open(self._url)
        self.find(self._MATCH_LIST)
        return self

    def click_odds(self, match_id: str, outcome: str) -> None:
        locator = (By.ID, f"odds-{match_id}-{outcome.lower()}")
        self.click(locator)

    def get_match_count_text(self) -> str:
        return self.get_text(self._MATCH_COUNT)

    def is_match_visible(self, match_id: str) -> bool:
        return self.is_visible((By.ID, f"match-card-{match_id}"))
