"""Reply keyboards used by the bot."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove


def get_phone_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqam yuborish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📱 Raqamni yuborish",
                    request_contact=True,
                )
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_remove_keyboard() -> ReplyKeyboardRemove:
    """Keyboard ni olib tashlash."""
    return ReplyKeyboardRemove()
