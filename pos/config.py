import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Store and till configuration
STORE_ID = os.getenv("STORE_ID", "S001")
TILL_ID = os.getenv("TILL_ID", "T01")

# Offline mode configuration
OFFLINE_MAX_TXNS = int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
OFFLINE_MAX_HOURS = int(os.getenv("OFFLINE_MAX_HOURS", "4"))

# Discount configuration
LINE_DISCOUNT_LIMIT_PCT = float(
    os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10")
)

TOTAL_DISCOUNT_LIMIT_PCT = float(
    os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15")
)

# No-receipt return configuration
NO_RECEIPT_DAILY_LIMIT_INR = float(
    os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000")
)
