from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class BalanceResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid", alias_generator=to_camel)

    balance: float
    currency: str
