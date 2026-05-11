"""Notification helpers that send messages via Telegram."""

from __future__ import annotations

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from database.connection import get_db
from database.models import Group, Lead
from database.repository.lead_repo import get_leads_by_status


def _admin_seen_keyboard(lead_id: int) -> InlineKeyboardMarkup:
    """Build admin seen inline keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Ko'rildi",
                    callback_data=f"seen_{lead_id}",
                )
            ]
        ]
    )


async def notify_admin(
    bot: Bot,
    admin_chat_id: int,
    lead: Lead,
    username: str | None,
    group: Group | None,
) -> None:
    """
    Menejarga yangi lead haqida xabar yuboradi.
    Admin ko'rildi keyboard bilan.
    """
    username_line = f"@{username}" if username else "-"
    if lead.status == "waiting":
        text = (
            "⚠️ Guruh topa olmadi!\n\n"
            f"👤 Ism: {lead.name}\n"
            f"📱 Telefon: {lead.phone}\n"
            f"💬 Telegram: {username_line}\n"
            f"📚 Daraja: {lead.level}\n"
            f"🕐 Vaqt: {lead.created_at}\n\n"
            "Murojaat qilish kerak!"
        )
    else:
        group_code = lead.group_id
        days = group.days if group else ""
        time = group.time if group else ""
        teacher = group.teacher if group else ""
        price = group.price if group else 0
        text = (
            "📥 Yangi o'quvchi!\n\n"
            f"👤 Ism: {lead.name}\n"
            f"📱 Telefon: {lead.phone}\n"
            f"💬 Telegram: {username_line}\n"
            f"📚 Daraja: {lead.level}\n"
            f"👥 Guruh: {group_code} | {days} {time}\n"
            f"👨‍🏫 Ustoz: {teacher}\n"
            f"💰 Narx: {price:,} so'm/oy\n"
            f"🕐 Vaqt: {lead.created_at}"
        )
    await bot.send_message(
        chat_id=admin_chat_id,
        text=text,
        reply_markup=_admin_seen_keyboard(int(lead.id or 0)),
    )


async def notify_student_confirmed(
    bot: Bot,
    telegram_id: int,
    center_name: str,
) -> None:
    """O'quvchiga to'lov tasdiqlandi xabari."""
    await bot.send_message(
        chat_id=telegram_id,
        text=(
            "✅ To'lovingiz tasdiqlandi.\n\n"
            f"{center_name} menejeri tez orada siz bilan bog'lanadi."
        ),
    )


async def notify_student_rejected(
    bot: Bot,
    telegram_id: int,
) -> None:
    """O'quvchiga to'lov rad etildi xabari."""
    await bot.send_message(
        chat_id=telegram_id,
        text=(
            "❌ To'lovingiz rad etildi.\n\n"
            "Iltimos, menejer bilan bog'lanib ma'lumotlarni aniqlashtiring."
        ),
    )


async def send_monthly_reminder(
    bot: Bot,
    card_number: str,
    card_holder: str,
    admin_username: str | None,
) -> None:
    """Tasdiqlangan o'quvchilarga oylik eslatma yuboradi."""
    db = await get_db()
    try:
        leads = await get_leads_by_status(db, "confirmed")
    finally:
        await db.close()

    admin_line = f"@{admin_username}" if admin_username else "Administrator"

    for lead in leads:
        text = (
            f"Hurmatli {lead.name}!\n\n"
            "O'quv to'lovini 10-sanagacha\n"
            "amalga oshirishingizni so'raymiz.\n\n"
            f"💳 Karta: {card_number}\n"
            f"👤 Egasi: {card_holder}\n\n"
            "To'lov chekini adminga yuboring:\n"
            f"👤 {admin_line}"
        )
        await bot.send_message(chat_id=lead.telegram_id, text=text)
