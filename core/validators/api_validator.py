from pydantic import ValidationError

from core.models.balance import BalanceResponse
from core.models.bet import ErrorResponse, PlaceBetResponse
from core.models.match import Match


def validate_matches(data: list) -> list[Match]:
    return [Match.model_validate(**item) for item in data]


def validate_balance(data: dict) -> BalanceResponse:
    return BalanceResponse.model_validate(**data)


def validate_place_bet(data: dict) -> PlaceBetResponse:
    return PlaceBetResponse.model_validate(**data)


def validate_error(data: dict) -> ErrorResponse:
    return ErrorResponse.model_validate(**data)


def is_valid_schema(model, data: dict) -> bool:
    try:
        model.model_validate(**data)
        return True

    except ValidationError:
        return False
