import logging

# python-telegram-bot
from telegram.ext import ApplicationBuilder, CommandHandler

from handlers import get_frame, start, videodata
from settings import get_settings
from framex_client import FrameXClient

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s ")
log = logging.getLogger("withrocket_bot")

# Read settings and validate bot token
SETTINGS = get_settings()

# Entrypoint
def main() -> None:
    
    # Build python-telegram-bot runtime (BotFather)
    app = ApplicationBuilder().token(SETTINGS.bot_token).build()
    
    # Register FrameX client before polling
    app.bot_data["fx"] = FrameXClient(SETTINGS.api_base)

    # Register functions
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("videodata", videodata))
    app.add_handler(CommandHandler("frame", get_frame))

    log.info("Bot starting with long polling...")

    # PTB polling, asyncio handles loop
    app.run_polling() 

if __name__ == "__main__":
    main()