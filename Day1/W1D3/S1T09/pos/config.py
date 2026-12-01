
import os
from dataclasses import dataclass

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


if __name__ == "__main__":
    print("POS Configuration")
    print("-----------------")
    print(settings)
