
import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


class Config:
    # MySQL Settings
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "clinic_user")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
    MYSQL_DB = os.getenv("MYSQL_DB", "clinic_booking_system")
    MYSQL_CURSORCLASS = "DictCursor"

    # Flask Security
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Session Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "False").lower() == "true"

    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

    # Development Settings
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
