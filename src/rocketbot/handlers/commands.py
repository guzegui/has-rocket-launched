import logging

# python-telegram-bot
from telegram import Update
from telegram.ext import ContextTypes

from rocketbot.config import get_settings
from rocketbot.clients.framex_client import FrameXClient
from rocketbot.clients.framex_client import FrameXClient
from rocketbot.keyboards import decision_keyboard, done_keyboard


# Read settings and validate bot token
SETTINGS = get_settings()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Use chat object to allow for callbacks
    chat = update.effective_chat
    await chat.send_message(
        "Welcome to *Rocket Launch Finder*!\n\n"
        "I'll help you pinpoint the *first* frame where the rocket lifts off. "
    )

    fx: FrameXClient = context.application.bot_data["fx"]
    video = context.user_data.get("video", SETTINGS.default_video)

    try:
        vm = await fx.get_video(video)
    except Exception as e:
        await chat.send_message(f"Error loading video: {e!r}")
        return

    await chat.send_message(
        "Let's find the *first* frame where the rocket has launched.\n"
        f"Video: Falcon Heavy Test Flight | 6/2/2018, Kennedy Space Center,  Florida (USA)\n"
        f"Total frames: {vm.frames}"
    )

    # Invariant: left is a definite 'No', right is earliest possible 'Yes'
    left = -1  # virtual "No before first frame"
    right = vm.frames - 1  # last real frame index

    await query_frame(update, context, video, left, right)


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


async def query_frame(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    video: str,
    left: int,
    right: int,
) -> None:
    """Fetch and send midpoint frame with Yes/No buttons."""
    assert right > left, "invalid interval"
    mid = (left + right) // 2

    # persist session state
    context.user_data["video"] = video
    context.user_data["left"] = left
    context.user_data["right"] = right
    context.user_data["mid"] = mid

    fx: FrameXClient = context.application.bot_data["fx"]
    try:
        img = await fx.get_frame_bytes(video, mid)
    except Exception as e:
        await update.effective_chat.send_message(f"Error fetching frame {mid}: {e!r}")
        return

    await update.effective_chat.send_photo(
        photo=img,
        caption=(f"Current frame: {mid}\n\n" "Has the rocket launched yet?"),
        reply_markup=decision_keyboard(mid),
    )


def is_mid_one(left: int, right: int) -> bool:
    # Done when only one frame remains between known No and Yes → answer is right
    return right - left <= 1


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


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await start(update, context)  # (update.effective_chat is present)
