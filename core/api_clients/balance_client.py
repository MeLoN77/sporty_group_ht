import requests

from core.base_client import BaseClient


class BalanceClient(BaseClient):
    def get_balance(self) -> requests.Response:
        return self.get("/api/balance")

    def reset_balance(self) -> requests.Response:
        return self.post("/api/reset-balance")
