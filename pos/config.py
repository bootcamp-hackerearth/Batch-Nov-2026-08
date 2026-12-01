import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class POSConfig:
    STORE_ID: str = os.getenv("STORE_ID", "S001")
    TILL_ID: str = os.getenv("TILL_ID", "T01")
    OFFLINE_MAX_TXNS: int = int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
    OFFLINE_MAX_HOURS: int = int(os.getenv("OFFLINE_MAX_HOURS", "4"))
    LINE_DISCOUNT_LIMIT_PCT: int = int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT: int = int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    NO_RECEIPT_DAILY_LIMIT_INR: int = int(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000"))


settings = POSConfig()

STORE_ID: str = settings.STORE_ID
TILL_ID: str = settings.TILL_ID
OFFLINE_MAX_TXNS: int = settings.OFFLINE_MAX_TXNS
OFFLINE_MAX_HOURS: int = settings.OFFLINE_MAX_HOURS
LINE_DISCOUNT_LIMIT_PCT: int = settings.LINE_DISCOUNT_LIMIT_PCT
TOTAL_DISCOUNT_LIMIT_PCT: int = settings.TOTAL_DISCOUNT_LIMIT_PCT
NO_RECEIPT_DAILY_LIMIT_INR: int = settings.NO_RECEIPT_DAILY_LIMIT_INR
