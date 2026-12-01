import os

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
    API_ID = int(os.getenv("API_ID", "12345"))
    API_HASH = os.getenv("API_HASH", "").strip()
    DB_URL = (os.getenv("DATABASE_URL") or os.getenv("MONGODB_URI") or "sqlite:///channel_autocaption.db").strip()
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "channel_autocaption").strip()
