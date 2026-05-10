import requests

from core.base_client import BaseClient


class BetClient(BaseClient):
    def place_bet(self, match_id: str, selection: str, stake: float) -> requests.Response:
        return self.post(
            "/api/place-bet",
            json={"matchId": match_id, "selection": selection, "stake": stake},
        )

    def place_bet_raw(self, payload: dict) -> requests.Response:
        return self.post("/api/place-bet", json=payload)
