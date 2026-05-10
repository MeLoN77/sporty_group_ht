import requests

from core.base_client import BaseClient


class MatchesClient(BaseClient):
    def get_matches(self) -> requests.Response:
        return self.get("/api/matches")
