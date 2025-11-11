import json
import logging
import os
from telegram.error import TelegramError
from telegram.ext import ContextTypes

def configure_logging() -> None:
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s "
    )

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logging.exception("Unhandled exception while processing update", exc_info=context.error)
    try:
        upd_text = update.to_dict() if hasattr(update, "to_dict") else str(update)
        logging.error("Update payload: %s", json.dumps(upd_text, ensure_ascii=False)[:2000])
    except Exception:
        pass
    try:
        chat = getattr(update, "effective_chat", None)
        if chat:
            await chat.send_message("⚠️ Oops, something went wrong. Please try again.")
    except TelegramError:
        pass
