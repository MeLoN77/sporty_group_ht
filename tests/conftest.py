from collections.abc import Generator

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from core.api_clients.balance_client import BalanceClient
from core.api_clients.bet_client import BetClient
from core.api_clients.matches_client import MatchesClient
from core.ui_module.bet_slip_page import BetSlipPage
from core.ui_module.match_list_page import MatchListPage
from core.utils import Utils

BASE_URL = Utils.get_env("BASE_URL", "https://qae-assignment-tau.vercel.app")
USER_ID = Utils.get_env("USER_ID", "test-user-roman")


def pytest_configure(config):
    allure_dir = config.getoption("--alluredir", default="reports/allure-results")
    env_props = {
        "BASE_URL": BASE_URL,
        "USER_ID": USER_ID,
        "BROWSER": Utils.get_env("BROWSER", "chrome"),
        "PYTHON_VERSION": __import__("sys").version.split()[0],
        "PLATFORM": __import__("platform").platform(),
        "IMPLICIT_WAIT": Utils.get_env("IMPLICIT_WAIT", "5"),
        "EXPLICIT_WAIT": Utils.get_env("EXPLICIT_WAIT", "10"),
    }
    if allure_dir:
        import os

        os.makedirs(allure_dir, exist_ok=True)
        env_file = os.path.join(allure_dir, "environment.properties")
        with open(env_file, "w") as f:
            for key, value in env_props.items():
                f.write(f"{key}={value}\n")


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def user_id() -> str:
    return USER_ID


@pytest.fixture(scope="session")
def matches_client(base_url: str, user_id: str) -> MatchesClient:
    return MatchesClient(base_url=base_url, user_id=user_id)


@pytest.fixture(scope="session")
def balance_client(base_url: str, user_id: str) -> BalanceClient:
    return BalanceClient(base_url=base_url, user_id=user_id)


@pytest.fixture(scope="function")
def bet_client(base_url: str, user_id: str) -> BetClient:
    return BetClient(base_url=base_url, user_id=user_id)


@pytest.fixture(scope="function")
def reset_balance(balance_client: BalanceClient) -> None:
    """Reset user balance before each test that modifies it."""
    balance_client.reset_balance()


@pytest.fixture(scope="function")
def driver() -> Generator[webdriver.Chrome, None, None]:
    """Provide a headless Chrome WebDriver instance."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")

    service = Service(ChromeDriverManager().install())
    chrome_driver = webdriver.Chrome(service=service, options=options)
    chrome_driver.implicitly_wait(int(Utils.get_env("IMPLICIT_WAIT", "5")))

    yield chrome_driver

    chrome_driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach screenshot to Allure report on UI test failure."""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        driver_fixture = item.funcargs.get("driver")
        if driver_fixture:
            screenshot = driver_fixture.get_screenshot_as_png()
            allure.attach(
                screenshot,
                name="screenshot_on_failure",
                attachment_type=allure.attachment_type.PNG,
            )


@pytest.fixture(scope="function")
def match_list_page(driver: webdriver.Chrome, base_url: str, user_id: str) -> MatchListPage:
    return MatchListPage(driver=driver, base_url=base_url, user_id=user_id)


@pytest.fixture(scope="function")
def bet_slip_page(driver: webdriver.Chrome) -> BetSlipPage:
    return BetSlipPage(driver=driver)
