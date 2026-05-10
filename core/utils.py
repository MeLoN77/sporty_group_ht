import os

from dotenv import load_dotenv

load_dotenv()


class Utils:
    @classmethod
    def get_env(cls, key: str, default: str | None = None) -> str:
        """Return the value of an environment variable or raise if missing."""
        value = os.environ.get(key, default)
        if value is None:
            raise OSError(f"Required environment variable '{key}' is not set.")
        return value

    @classmethod
    def calculate_payout(cls, stake: float, odds: float) -> float:
        """Return the expected payout rounded to 2 decimal places."""
        return round(stake * odds, 2)

    @classmethod
    def is_valid_stake(cls, stake: float) -> bool:
        """Return True if stake is within allowed range and precision."""
        return 1.00 <= stake <= 100.00 and round(stake, 2) == stake
