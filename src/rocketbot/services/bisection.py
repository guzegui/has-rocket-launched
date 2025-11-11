from telegram import Update
from telegram.ext import ContextTypes

from rocketbot.clients.framex_client import FrameXClient
from rocketbot.keyboards import decision_keyboard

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

    # Persist session state
    context.user_data["video"] = video
    context.user_data["left"] = left
    context.user_data["right"] = right
    context.user_data["mid"] = mid

    fx: FrameXClient = context.application.bot_data["fx"]
    img = await fx.get_frame_bytes(video, mid)

    await update.effective_chat.send_photo(
        photo=img,
        caption=(
            f"Video: {video}\n"
            f"Current frame: {mid}\n\n"
            "Has the rocket launched yet in THIS frame?"
        ),
        reply_markup=decision_keyboard(mid),
    )

def is_mid_one(left: int, right: int) -> bool:
    # Done when only one frame remains -> answer is 'right'
    return right - left <= 1
