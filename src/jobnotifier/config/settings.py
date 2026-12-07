import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project directory
load_dotenv()

# Find project base directory
BASE_DIR = Path(__file__).resolve().parents[3]


class Settings:
    CRON_SECRET = os.getenv("CRON_SECRET", "")
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    EMAIL_SENDER = os.getenv("EMAIL_SENDER", "test@example.com")
    EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "recipient@example.com")

    # Database path (resolve relative to project base if needed)
    _db_path = os.getenv("DATABASE_PATH", "job_notifier.db")
    DATABASE_PATH = str(BASE_DIR / _db_path) if not Path(_db_path).is_absolute() else _db_path
    DATABASE_URL = os.getenv("DATABASE_URL", "")

    # Mappings file path (resolve relative to project base if needed)
    _mappings_path = os.getenv("MAPPINGS_FILE_PATH", "category_mappings.yaml")
    MAPPINGS_FILE_PATH = str(BASE_DIR / _mappings_path) if not Path(_mappings_path).is_absolute() else _mappings_path

    # Additional job filters
    TARGET_PAST_DAYS = int(os.getenv("TARGET_PAST_DAYS", "0"))
