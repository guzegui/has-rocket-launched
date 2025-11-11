import logging

# python-telegram-bot
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from settings import get_settings

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s ")
log = logging.getLogger("withrocket_bot")

# Read settings and validate bot token
SETTINGS = get_settings()

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("It's aliiiiive!")
    

# Entrypoint
def main() -> None:
    
    # Build python-telegram-bot runtime (BotFather)
    app = ApplicationBuilder().token(SETTINGS.bot_token).build()
    
    # Register /start
    app.add_handler(CommandHandler("start", start))

    log.info("Bot starting with long polling...")

    # PTB polling, asyncio handles loop
    app.run_polling() 

if __name__ == "__main__":
    main()