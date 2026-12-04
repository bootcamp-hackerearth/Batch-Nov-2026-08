import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    _ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
    if _ENV_PATH.exists():
        load_dotenv(_ENV_PATH)
except ImportError:
    # Falls back to os.environ / TDD Section 19 defaults if python-dotenv is not installed
    pass


@dataclass(frozen=True)
class POSConfig:
    # TDD Section 19 Defaults
    STORE_ID: str = os.getenv("STORE_ID", "S001")
    TILL_ID: str = os.getenv("TILL_ID", "T01")
    OFFLINE_MAX_TXNS: int = int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
    OFFLINE_MAX_HOURS: int = int(os.getenv("OFFLINE_MAX_HOURS", "4"))
    LINE_DISCOUNT_LIMIT_PCT: int = int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT: int = int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    NO_RECEIPT_DAILY_LIMIT_INR: int = int(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000"))

    # Secrets loaded from .env (never hardcoded)
    MANAGER_OVERRIDE_PIN_HASH: str = os.getenv("MANAGER_OVERRIDE_PIN_HASH", "")
    PAYMENT_GATEWAY_API_KEY: str = os.getenv("PAYMENT_GATEWAY_API_KEY", "")


settings = POSConfig()


if __name__ == "__main__":
    print("=== RET-CP-02 POS Configuration (TDD Section 19) ===")
    print(f"STORE_ID                   : {settings.STORE_ID}")
    print(f"TILL_ID                    : {settings.TILL_ID}")
    print(f"OFFLINE_MAX_TXNS           : {settings.OFFLINE_MAX_TXNS}")
    print(f"OFFLINE_MAX_HOURS          : {settings.OFFLINE_MAX_HOURS}")
    print(f"LINE_DISCOUNT_LIMIT_PCT    : {settings.LINE_DISCOUNT_LIMIT_PCT}%")
    print(f"TOTAL_DISCOUNT_LIMIT_PCT   : {settings.TOTAL_DISCOUNT_LIMIT_PCT}%")
    print(f"NO_RECEIPT_DAILY_LIMIT_INR : INR {settings.NO_RECEIPT_DAILY_LIMIT_INR}")
