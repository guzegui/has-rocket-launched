from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackQueryHandler

def decision_keyboard(mid: int) -> InlineKeyboardMarkup:
    # encode the user's answer + the frame shown
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Yes, launched", callback_data=f"ans:yes:{mid}"),
                InlineKeyboardButton("No, not yet", callback_data=f"ans:no:{mid}"),
            ],
            [InlineKeyboardButton("Restart", callback_data="restart")],
        ]
    )

def done_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("Restart", callback_data="restart")]])

def welcome_keyboard():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("👉 Begin!", callback_data="restart")]]
    )