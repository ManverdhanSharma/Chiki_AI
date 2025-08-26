# config.py - CHIKI AI Configuration
import os
from pathlib import Path

# Try to load environment variables, but don't fail if .env doesn't exist
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Using default values.")
except FileNotFoundError:
    print("Warning: .env file not found. Using default values.")

# AI Assistant Identity
AI_NAME = "CHIKI"
AI_FULL_NAME = "CHIKI Corporate AI Assistant"
VERSION = "1.0.0"

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = DATA_DIR / "logs" / "application"
MODELS_DIR = DATA_DIR / "models"
CACHE_DIR = DATA_DIR / "cache"
TEMP_DIR = DATA_DIR / "temp"

# Database settings
DATABASE_DIR = DATA_DIR / "databases"
MAIN_DB = DATABASE_DIR / "chiki_main.db"
USER_PROFILES_DB = DATABASE_DIR / "user_profiles.db"
TASK_HISTORY_DB = DATABASE_DIR / "task_history.db"

# Voice settings
WAKE_WORDS = ["hey chiki", "hello chiki", "chiki"]
VOICE_RATE = 150
VOICE_VOLUME = 0.8

# File organization settings
WATCH_FOLDERS = [
    str(Path.home() / "Downloads"),
    str(Path.home() / "Desktop"),
    str(Path.home() / "Documents")
]

# Task management settings
DEFAULT_TASK_PRIORITY = 2
NOTIFICATION_INTERVALS = [15, 60, 240]  # Minutes before deadline

# Security settings
ENCRYPTION_KEY = os.getenv('DATABASE_ENCRYPTION_KEY', 'chiki_ai_development_key_32_chars')
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
DEBUG_MODE = os.getenv('DEBUG_MODE', 'True').lower() == 'true'

# Ensure directories exist
for directory in [DATA_DIR, LOGS_DIR, MODELS_DIR, CACHE_DIR, TEMP_DIR, DATABASE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

print(f"✅ CHIKI configuration loaded successfully!")
