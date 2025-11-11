import logging
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler

from rocketbot.config import get_settings
from rocketbot.clients.framex_client import FrameXClient
from rocketbot.handlers.commands import start, videodata, get_frame, restart
from rocketbot.handlers.callbacks import on_callback
from rocketbot.utils.logging import configure_logging, error_handler

def main() -> None:
    configure_logging()
    settings = get_settings()

    app = ApplicationBuilder().token(settings.bot_token).build()
    app.bot_data["fx"] = FrameXClient(settings.api_base)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("videodata", videodata))
    app.add_handler(CommandHandler("frame", get_frame))
    app.add_handler(CommandHandler("restart", restart))
    app.add_handler(CallbackQueryHandler(on_callback))

    app.add_error_handler(error_handler)

    logging.getLogger(__name__).info("Bot starting with long polling...")
    app.run_polling()
