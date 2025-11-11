import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s ")
log = logging.getLogger("withrocket_bot")

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("It's aliiiiive!")
    

# Entrypoint
def main() -> None:
    
    if not BOT_TOKEN:
        raise SystemExit("Missing bot token in env")
    
    # Build python-telegram-bot runtime (BotFather)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    
    # Register /start
    app.add_handler(CommandHandler("start", start))

    log.info("Bot starting with long polling...")

    # PTB polling, asyncio handles loop
    app.run_polling() 

if __name__ == "__main__":
    main()