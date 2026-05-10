from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class PlaceBetRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    matchId: str  # noqa
    selection: Literal["HOME", "DRAW", "AWAY"]
    stake: float


class PlaceBetResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    message: str
    matchId: str  # noqa
    selection: str
    stake: float
    odds: float
    payout: float
    balance: float
    currency: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    error: str
    message: str | None = None
