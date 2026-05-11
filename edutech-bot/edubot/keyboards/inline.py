"""Inline keyboards used by the bot."""

from __future__ import annotations

from datetime import datetime

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config.constants import EMOJIS, LEVEL_LABELS
from database.models import Group


def get_level_keyboard() -> InlineKeyboardMarkup:
    """Daraja tanlash uchun tugmalar."""
    rows: list[list[InlineKeyboardButton]] = []
    for level_key, level_label in LEVEL_LABELS.items():
        rows.append(
            [
                InlineKeyboardButton(
                    text=level_label,
                    callback_data=f"level_{level_key}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _format_start_date_label(iso_date: str) -> str:
    """Format ISO date as Uzbek month label for UI."""
    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    month_names = {
        1: "Yanvar",
        2: "Fevral",
        3: "Mart",
        4: "April",
        5: "May",
        6: "Iyun",
        7: "Iyul",
        8: "Avgust",
        9: "Sentabr",
        10: "Oktabr",
        11: "Noyabr",
        12: "Dekabr",
    }
    return f"{dt.day}-{month_names[dt.month]}dan"


def get_groups_keyboard(groups: list[Group]) -> InlineKeyboardMarkup:
    """Guruhlar ro'yxati uchun tugmalar."""
    rows: list[list[InlineKeyboardButton]] = []

    for group in groups:
        group_code = str(group.group_code)
        is_open = bool(group.is_open)

        if not is_open:
            start_date = group.start_date
            start_label = _format_start_date_label(start_date) if start_date else ""
            text = f"{EMOJIS['soon']} {group_code} | {start_label}".strip()
        else:
            max_students = int(group.max_students)
            current_students = int(group.current_students)
            free_seats = max_students - current_students

            prefix = ""
            if current_students >= max_students - 1:
                prefix = f"{EMOJIS['warning']} "

            days = str(group.days)
            time = str(group.time)
            text = f"{prefix}{group_code} | {days} {time} | {free_seats} joy"

        rows.append(
            [
                InlineKeyboardButton(
                    text=text,
                    callback_data=f"group_{group_code}",
                )
            ]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_contact_admin_keyboard() -> InlineKeyboardMarkup:
    """Admin bilan bog'lanish tugmasi."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📞 Admin bilan bog'lanish",
                    callback_data="contact_admin",
                )
            ],
        ]
    )
