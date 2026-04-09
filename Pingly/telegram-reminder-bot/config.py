import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Bot Token from BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Timezone settings (default to Asia/Kolkata as requested)
TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")

# Database Path relative to this configuration file
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "reminders.db")

# Ensure the 'data' directory exists for SQLite
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
