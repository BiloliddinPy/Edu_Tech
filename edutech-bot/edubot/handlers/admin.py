"""Admin callbacks to confirm or reject requests."""

from aiogram import F, Router
from aiogram.filters import Filter
from aiogram.types import CallbackQuery

from config.settings import load_settings
from database.connection import get_db
from database.repository.lead_repo import get_lead_by_id, update_lead_status
from services.notification_service import (
    notify_student_confirmed,
    notify_student_rejected,
)
from services.student_service import confirm_lead, reject_lead

router = Router()


class AdminFilter(Filter):
    """Allow callbacks only from the configured admin chat/user."""

    async def __call__(self, callback: CallbackQuery) -> bool:
        settings = load_settings()
        return (
            settings.admin_chat_id is not None
            and callback.from_user.id == int(settings.admin_chat_id)
        )


@router.callback_query(AdminFilter(), F.data.startswith("confirm_"))
async def confirm_lead_handler(callback: CallbackQuery) -> None:
    """
    lead_id ni callback dan oladi.
    confirm_lead chaqiradi.
    O'quvchiga notify_student_confirmed yuboradi.
    Adminga: "Tasdiqlandi ✅" deydi.
    """
    lead_id_raw = (callback.data or "").removeprefix("confirm_")
    if not lead_id_raw.isdigit():
        await callback.answer("Noto'g'ri ID", show_alert=True)
        return

    lead_id = int(lead_id_raw)
    settings = load_settings()

    db = await get_db()
    try:
        lead = await get_lead_by_id(db, lead_id)
        await confirm_lead(db, lead_id)
    finally:
        await db.close()

    if lead is not None:
        await notify_student_confirmed(
            bot=callback.bot,
            telegram_id=lead.telegram_id,
            center_name=settings.center_name,
        )

    await callback.message.answer("Tasdiqlandi ✅")
    await callback.answer()


@router.callback_query(AdminFilter(), F.data.startswith("reject_"))
async def reject_lead_handler(callback: CallbackQuery) -> None:
    """
    lead_id ni callback dan oladi.
    reject_lead chaqiradi.
    O'quvchiga notify_student_rejected yuboradi.
    Adminga: "Rad etildi ❌" deydi.
    """
    lead_id_raw = (callback.data or "").removeprefix("reject_")
    if not lead_id_raw.isdigit():
        await callback.answer("Noto'g'ri ID", show_alert=True)
        return

    lead_id = int(lead_id_raw)

    db = await get_db()
    try:
        lead = await get_lead_by_id(db, lead_id)
        await reject_lead(db, lead_id)
    finally:
        await db.close()

    if lead is not None:
        await notify_student_rejected(
            bot=callback.bot,
            telegram_id=lead.telegram_id,
        )

    await callback.message.answer("Rad etildi ❌")
    await callback.answer()


@router.callback_query(AdminFilter(), F.data.startswith("seen_"))
async def seen_handler(callback: CallbackQuery) -> None:
    """
    Admin "Ko'rildi" bosadi.
    Lead status → "seen" ga o'zgaradi.
    Xabar tahrirlanadi: "✅ Ko'rildi"
    """
    lead_id_raw = (callback.data or "").removeprefix("seen_")
    if not lead_id_raw.isdigit():
        await callback.answer("Noto'g'ri ID", show_alert=True)
        return

    lead_id = int(lead_id_raw)
    db = await get_db()
    try:
        await update_lead_status(db, lead_id, "seen")
    finally:
        await db.close()

    if callback.message:
        await callback.message.edit_text("✅ Ko'rildi")
    await callback.answer()
