from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class Odds(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    home: float
    draw: float
    away: float


class Match(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    id: str
    competition: str
    kickoffDate: str  # noqa
    homeTeam: str  # noqa
    awayTeam: str  # noqa
    odds: Odds
