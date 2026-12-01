import os


STORE_ID = os.getenv("STORE_ID", "TDD_STORE_ID")
TILL_ID = os.getenv("TILL_ID", "TDD_TILL_ID")


OFFLINE_MAX_TXNS = int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
OFFLINE_MAX_HOURS = int(os.getenv("OFFLINE_MAX_HOURS", "4"))


LINE_DISCOUNT_LIMIT_PCT = float(
    os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10")
)

TOTAL_DISCOUNT_LIMIT_PCT = float(
    os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15")
)

# No Receipt Return Configuration
NO_RECEIPT_DAILY_LIMIT_INR = int(
    os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000")
)