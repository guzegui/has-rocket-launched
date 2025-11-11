import logging
import json

# python-telegram-bot
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.error import TelegramError

from handlers import get_frame, start, videodata, on_callback, restart
from settings import get_settings
from framex_client import FrameXClient

# Logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s "
)
log = logging.getLogger("withrocket_bot")

# Read settings and validate bot token
SETTINGS = get_settings()

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    # 1) Log the exception with traceback
    logging.exception("Unhandled exception while processing update", exc_info=context.error)

    # 2) Log a compact snapshot of the update (helps repro without leaking secrets)
    try:
        upd_text = update.to_dict() if hasattr(update, "to_dict") else str(update)
        logging.error("Update payload: %s", json.dumps(upd_text, ensure_ascii=False)[:2000])
    except Exception:
        pass

    # 3) Optional: notify the user that something went wrong (avoid loops)
    try:
        chat = getattr(update, "effective_chat", None)
        if chat:
            await chat.send_message("⚠️ Oops, something went wrong. Please try again.")
    except TelegramError:
        pass

# Entrypoint
def main() -> None:

    # Build python-telegram-bot runtime (BotFather)
    app = ApplicationBuilder().token(SETTINGS.bot_token).build()

    # Better error handling
    app.add_error_handler(error_handler)


    # Register FrameX client before polling
    app.bot_data["fx"] = FrameXClient(SETTINGS.api_base)

    # Register functions
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("videodata", videodata))
    app.add_handler(CommandHandler("frame", get_frame))
    app.add_handler(CommandHandler("restart", restart))

    log.info("Bot starting with long polling...")

    # PTB polling, asyncio handles loop
    app.run_polling()


if __name__ == "__main__":
    main()
