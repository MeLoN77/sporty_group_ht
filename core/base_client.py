import requests

from core.logger import logs
from core.utils import Utils


class BaseClient:
    def __init__(self, base_url: str, user_id: str) -> None:
        """Initialise session with base URL and user authentication header."""
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"x-user-id": user_id, "Content-Type": "application/json"})
        self.utils = Utils

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """Send a GET request to the given endpoint."""
        url = f"{self.base_url}{endpoint}"
        logs.debug(f"GET {url}")
        response = self.session.get(url, **kwargs)
        logs.debug(f"Response {response.status_code}: {response.text[:200]}")
        return response

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """Send a POST request to the given endpoint."""
        url = f"{self.base_url}{endpoint}"
        logs.debug(f"POST {url} | body: {kwargs.get('json')}")
        response = self.session.post(url, **kwargs)
        logs.debug(f"Response {response.status_code}: {response.text[:200]}")
        return response
