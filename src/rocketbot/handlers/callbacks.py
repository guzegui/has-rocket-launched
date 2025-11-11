from telegram import Update
from telegram.ext import ContextTypes

from rocketbot.clients.framex_client import FrameXClient
from rocketbot.clients.framex_client import FrameXClient
from rocketbot.keyboards import done_keyboard
from rocketbot.config import get_settings

from rocketbot.handlers.commands import start, is_mid_one, query_frame

SETTINGS = get_settings()

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    data = q.data or ""

    if data == "restart":
        context.user_data.clear()
        await start(update, context)  # (update.effective_chat is present)
        return

    if not data.startswith("ans:"):
        await q.edit_message_caption(caption="Unexpected action.", reply_markup=None)
        return

    try:
        _, answer, mid_str = data.split(":")
        mid = int(mid_str)
    except Exception:
        await q.edit_message_caption(caption="Bad callback payload.", reply_markup=None)
        return

    video = context.user_data.get("video", SETTINGS.default_video)
    left = int(context.user_data.get("left", -1))
    right = int(context.user_data.get("right", -1))
    saved_mid = int(context.user_data.get("mid", -1))

    # Ignore taps from old messages
    if mid != saved_mid:
        return

    # Bisection update
    if answer == "yes":
        right = mid
    else:
        left = mid

    context.user_data["left"] = left
    context.user_data["right"] = right

    if is_mid_one(left, right):
        # Found the first 'Yes' frame = right
        fx: FrameXClient = context.application.bot_data["fx"]
        try:
            img = await fx.get_frame_bytes(video, right)
            await q.message.reply_photo(
                photo=img,
                caption=(
                    f"✅ Found it!\n"
                    f"First launch frame: {right}\n"
                    f"Video: {video}\n\n"
                    "Use /start to run again, /frame <n> to fetch any frame, or /videodata for info on the video."
                ),
                reply_markup=done_keyboard(),
            )
        except Exception:
            await q.message.reply_text(
                f"✅ Found it! First launch frame: {right}\nVideo: {video}",
                reply_markup=done_keyboard(),
            )
        return

    # Continue the search
    await query_frame(update, context, video, left, right)
