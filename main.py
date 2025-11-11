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

async def get_frame(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a specific frame as a JPEG. Usage: /frame 34000"""
    if not context.args:
        await update.message.reply_text("Usage: /frame <frame_number>")
        return

    # Parse index
    try:
        idx = int(context.args[0])
        if idx < 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("Frame number must be a non-negative integer.")
        return

    fx: FrameXClient = context.application.bot_data["fx"]

    # (Just in case) validate against total frames
    try:
        vm = await fx.get_video(SETTINGS.default_video)
        if idx >= vm.frames:
            await update.message.reply_text(
                f"Out of range. Try 0..{vm.frames - 1} (video has {vm.frames} frames)."
            )
            return
    except Exception as e:
        # If metadata fetch fails, try the frame endpoint below
        logging.warning("Couldn't fetch metadata before frame: %r", e)

    # Fetch & send image
    try:
        img = await fx.get_frame_bytes(SETTINGS.default_video, idx)
        await update.message.reply_photo(
            photo=img,
            caption=f"{SETTINGS.default_video}\nFrame {idx}",
        )
    except Exception as e:
        await update.message.reply_text(f"Error fetching frame {idx}: {e!r}")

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