
import os


STORE_ID = os.getenv("STORE_ID", "S001")
TILL_ID = os.getenv("TILL_ID", "T01")


OFFLINE_MAX_TXNS = int(os.getenv("OFFLINE_MAX_TXNS", 5000))
OFFLINE_MAX_HOURS = int(os.getenv("OFFLINE_MAX_HOURS", 4))


LINE_DISCOUNT_LIMIT_PCT = float(os.getenv("LINE_DISCOUNT_LIMIT_PCT", 10))
TOTAL_DISCOUNT_LIMIT_PCT = float(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", 15))


NO_RECEIPT_DAILY_LIMIT_INR = float(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", 2000))



# MySQL Database Configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:Amir%404114@localhost:3306/retail_pos_db"
)
