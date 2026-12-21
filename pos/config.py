import os
from dotenv import load_dotenv


load_dotenv(".env")


class Config:
    STORE_ID=os.getenv("STORE_ID", "S1")
    TILL_ID=os.getenv("TILL_ID", "T1")
    OFFLINE_MAX_TXNS=int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
    OFFLINE_MAX_HOURS=int(os.getenv("OFFLINE_MAX_HOURS", "4"))
    LINE_DISCOUNT_LIMIT_PCT=int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT=int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    NO_RECEIPT_DAILY_LIMIT_INR=int(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000"))
    MANAGER_PINS={"M01": os.getenv("MANAGER_PIN", "1234")}

    DATABASE_URL=os.getenv("DATABASE_URL","mysql+pymysql://root@localhost:3306/pos_db")

    SECRET_KEY=os.getenv("SECRET_KEY","dev-secret-key")

