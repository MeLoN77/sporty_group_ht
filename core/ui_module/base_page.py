from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC  # noqa
from selenium.webdriver.support.ui import WebDriverWait

from core.logger import logs


class BasePage:
    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url: str) -> None:
        logs.info(f"Opening: {url}")
        self.driver.get(url)

    def find(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_clickable(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(locator))

    def find_visible(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator: tuple) -> None:
        logs.debug(f"Click: {locator}")
        self.find_clickable(locator).click()

    def get_text(self, locator: tuple) -> str:
        return self.find_visible(locator).text.strip()

    def is_visible(self, locator: tuple) -> bool:
        try:
            return self.find_visible(locator).is_displayed()
        except Exception:
            return False
