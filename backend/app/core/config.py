import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


class Settings:
    ML_MODE = os.getenv("ML_MODE", "full").lower()

    APP_NAME = os.getenv("APP_NAME", "ReFind")

    APP_ENV = os.getenv("APP_ENV", "development")

    SUPABASE_URL = os.getenv("SUPABASE_URL", "")

    SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")

    SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")


settings = Settings()
