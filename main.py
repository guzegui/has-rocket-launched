import logging

# python-telegram-bot
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from settings import get_settings
from framex_client import FrameXClient

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s ")
log = logging.getLogger("withrocket_bot")

# Read settings and validate bot token
SETTINGS = get_settings()

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("It's aliiiiive!")
    
async def videodata(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fx: FrameXClient = context.application.bot_data["fx"]
    try:
        vm = await fx.get_video(SETTINGS.default_video)
        msg = (
            f"*Video*: {vm.name}\n"
            f"{vm.width}×{vm.height}\n"
            f"Frames: {vm.frames}\n"
            f"FPS: {vm.fps:.3f} ({vm.frame_rate_num}/{vm.frame_rate_den})\n"
            f"[First frame]({vm.first_frame_url})\n"
            f"[Last frame]({vm.last_frame_url})"
        )
        await update.message.reply_markdown(msg, disable_web_page_preview=True)
    except Exception as e:
        await update.message.reply_text(f"Error fetching metadata: {e!r}")

# Entrypoint
def main() -> None:
    
    # Build python-telegram-bot runtime (BotFather)
    app = ApplicationBuilder().token(SETTINGS.bot_token).build()
    
    # Register FrameX client before polling
    app.bot_data["fx"] = FrameXClient(SETTINGS.api_base)

    # Register functions
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("videodata", videodata))

    log.info("Bot starting with long polling...")

    # PTB polling, asyncio handles loop
    app.run_polling() 

if __name__ == "__main__":
    main()