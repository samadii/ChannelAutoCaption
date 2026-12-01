import logging
from pyrogram import Client
from config import Config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("pyrogram").setLevel(logging.WARNING)

class AutoCaptionBot(Client):
    def __init__(self):
        super().__init__(
            name="Captioner",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            bot_token=Config.BOT_TOKEN,
            workers=20,
            plugins={"root": "plugins"},
        )

if __name__ == "__main__":
    if not Config.BOT_TOKEN or not Config.API_HASH or Config.API_ID == 12345:
        raise RuntimeError("Configure BOT_TOKEN, API_ID and API_HASH environment variables.")
    AutoCaptionBot().run()
