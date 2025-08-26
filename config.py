# config.py - CHIKI AI Configuration (Safe Testing Mode)
import os
from pathlib import Path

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

# File organization settings - ONLY DOWNLOADS FOR TESTING
WATCH_FOLDERS = [
    str(Path.home() / "Downloads")  # Only Downloads folder
]

# Task management settings
DEFAULT_TASK_PRIORITY = 2
NOTIFICATION_INTERVALS = [15, 60, 240]

# Security settings (hardcoded for development)
ENCRYPTION_KEY = 'chiki_ai_development_key_32_chars'
LOG_LEVEL = 'INFO'
DEBUG_MODE = True

# Ensure directories exist
for directory in [DATA_DIR, LOGS_DIR, MODELS_DIR, CACHE_DIR, TEMP_DIR, DATABASE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

print(f"✅ CHIKI configuration loaded - SAFE MODE (Downloads only)")
