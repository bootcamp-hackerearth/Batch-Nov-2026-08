import os
from dotenv import load_dotenv


# load env vars from .env first, or use .env.example defaults
load_dotenv(".env")
load_dotenv(".env.example")


class Config:
    # store and till ids
    STORE_ID=os.getenv("STORE_ID", "S001")
    TILL_ID=os.getenv("TILL_ID", "T01")
    # max bills & hrs offline before blocking card/upi
    OFFLINE_MAX_TXNS=int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
    OFFLINE_MAX_HOURS=int(os.getenv("OFFLINE_MAX_HOURS", "4"))
    # disc % cap before manager pin needed
    LINE_DISCOUNT_LIMIT_PCT=int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT=int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    # max no reciept refund per phn in 1 day (rupees)
    NO_RECEIPT_DAILY_LIMIT_INR=int(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000"))
    # manager id -> pin dict
    MANAGER_PINS={"M01": os.getenv("MANAGER_PIN", "1234")}

    DATABASE_URL=os.getenv("DATABASE_URL","mysql+pymysql://root@localhost:3306/pos_db")

    SECRET_KEY=os.getenv("SECRET_KEY","blahblahblah_secret")

