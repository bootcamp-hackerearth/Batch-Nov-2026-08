
import os
from dotenv import load_dotenv

# Locate the existing pos/.env file
POS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

ENV_FILE = os.path.join(POS_DIR, ".env")

load_dotenv(ENV_FILE, override=True)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MANAGER_PIN = os.getenv("MANAGER_PIN")
