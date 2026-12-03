import os
from pathlib import Path


# simple loader so it works even without python-dotenv installed
def load_env_file(file_path: Path) -> None:
    if not file_path.is_file():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            clean = line.split("#", 1)[0].strip()
            if "=" not in clean:
                continue
            key, val = clean.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())


base_dir = Path(__file__).resolve().parent
load_env_file(base_dir / ".env")
load_env_file(base_dir / ".env.example")


class Config:
    STORE_ID: str = os.getenv("STORE_ID", "S001")
    TILL_ID: str = os.getenv("TILL_ID", "T01")
    OFFLINE_MAX_TXNS: int = int(os.getenv("OFFLINE_MAX_TXNS", "5000"))
    OFFLINE_MAX_HOURS: int = int(os.getenv("OFFLINE_MAX_HOURS", "4"))
    LINE_DISCOUNT_LIMIT_PCT: int = int(os.getenv("LINE_DISCOUNT_LIMIT_PCT", "10"))
    TOTAL_DISCOUNT_LIMIT_PCT: int = int(os.getenv("TOTAL_DISCOUNT_LIMIT_PCT", "15"))
    NO_RECEIPT_DAILY_LIMIT_INR: int = int(os.getenv("NO_RECEIPT_DAILY_LIMIT_INR", "2000"))
    SYNC_URL: str = os.getenv("SYNC_URL", "http://localhost:8000/api/v1/sync")
