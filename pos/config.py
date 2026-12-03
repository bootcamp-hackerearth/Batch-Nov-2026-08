from dotenv import load_dotenv
import os

load_dotenv('.env.example')

class Config:
    STORE_ID=os.getenv('STORE_ID')
    TILL_ID=os.getenv('TILL_ID')
    OFFLINE_MAX_TXNS=os.getenv('OFFLINE_MAX_TXNS')
    OFFLINE_MAX_HOURS=os.getenv('OFFLINE_MAX_HOURS')
    LINE_DISCOUNT_LIMIT_PCT = int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT = int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    NO_RECEIPT_DAILY_LIMIT_INR=os.getenv('NO_RECEIPT_DAILY_LIMIT_INR')
  



    