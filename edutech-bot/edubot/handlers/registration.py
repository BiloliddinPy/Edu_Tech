"""User registration flow handlers."""

from datetime import datetime

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config.constants import MESSAGES
from config.settings import load_settings
from database.connection import get_db
from keyboards.inline import (
    get_contact_admin_keyboard,
    get_groups_keyboard,
    get_level_keyboard,
)
from keyboards.reply import get_phone_keyboard
from services.group_service import get_group_by_code, get_groups_by_level
from services.notification_service import notify_admin
from services.student_service import register_student
from states.user_states import RegistrationStates

router = Router()


def _format_start_date(iso_date: str) -> str:
    """Format ISO date as Uzbek month label for messages."""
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


@router.message(RegistrationStates.waiting_for_name)
async def name_handler(message: Message, state: FSMContext) -> None:
    """
    Ismni saqlaydi.
    Daraja klaviaturasini yuboradi.
    waiting_for_level ga o'tadi.
    """
    name = (message.text or "").strip()
    if not name:
        await message.answer(MESSAGES["ask_name"], parse_mode="Markdown")
        return

    await state.update_data(name=name)
    await message.answer(MESSAGES["ask_level"], reply_markup=get_level_keyboard())
    await state.set_state(RegistrationStates.waiting_for_level)


@router.callback_query(RegistrationStates.waiting_for_level, F.data.startswith("level_"))
async def level_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Darajani saqlaydi.
    Shu darajadagi guruhlarni ko'rsatadi.
    waiting_for_group ga o'tadi.
    """
    level = (callback.data or "").removeprefix("level_")
    if not level:
        await callback.answer()
        return

    await state.update_data(level=level)

    groups = await get_groups_by_level(level)
    if not groups:
        await state.update_data(no_group=True)
        await callback.message.answer(
            MESSAGES["ask_phone"], reply_markup=get_phone_keyboard()
        )
        await callback.answer()
        await state.set_state(RegistrationStates.waiting_for_phone)
        return

    await callback.message.answer(
        MESSAGES["ask_group"],
        reply_markup=get_groups_keyboard(groups),
    )
    await callback.answer()
    await state.set_state(RegistrationStates.waiting_for_group)


@router.callback_query(RegistrationStates.waiting_for_group, F.data.startswith("group_"))
async def group_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Guruhni saqlaydi va telefon raqam so'raydi.
    waiting_for_phone ga o'tadi.
    """
    group_code = (callback.data or "").removeprefix("group_")
    group = await get_group_by_code(group_code)
    if group is None:
        await callback.answer("Guruh topilmadi.", show_alert=True)
        return

    await state.update_data(
        group_id=group_code,
        group_code=group.group_code,
        days=group.days,
        time=group.time,
        teacher=group.teacher,
        location=group.location,
        price=group.price,
        is_open=group.is_open,
        start_date=group.start_date,
        no_group=False,
    )
    await callback.message.answer(
        MESSAGES["ask_phone"],
        reply_markup=get_phone_keyboard(),
    )
    await callback.answer()
    await state.set_state(RegistrationStates.waiting_for_phone)


@router.message(RegistrationStates.waiting_for_phone)
async def phone_handler(message: Message, state: FSMContext) -> None:
    """
    Telefon raqamni saqlaydi.
    (contact yoki qo'lda yozilgan)
    Lead yaratadi va adminga xabar yuboradi.
    O'quvchiga tasdiq xabari yuboradi.
    """
    phone: str = ""
    username: str | None = None
    if message.contact and message.contact.phone_number:
        phone = message.contact.phone_number.strip()
        if not phone.startswith("+"):
            phone = f"+{phone}"
        username = getattr(message.contact, "username", None)
    else:
        phone = (message.text or "").strip()
    if username is None and message.from_user:
        username = message.from_user.username

    if not phone:
        await message.answer(MESSAGES["ask_phone"], reply_markup=get_phone_keyboard())
        return

    await state.update_data(phone=phone, username=username)

    settings = load_settings()
    data = await state.get_data()

    name = str(data.get("name", "")).strip()
    level = str(data.get("level", "")).strip()
    group_id = str(data.get("group_id", "")).strip()
    phone = str(data.get("phone", "")).strip()
    username = data.get("username")
    telegram_id = message.from_user.id if message.from_user else 0
    no_group = bool(data.get("no_group"))

    db = await get_db()
    try:
        lead = await register_student(
            db=db,
            telegram_id=telegram_id,
            name=name,
            phone=phone,
            level=level,
            group_id=group_id,
            status="waiting" if no_group else "enrolled",
        )

        if settings.admin_chat_id is not None:
            if no_group:
                await notify_admin(
                    bot=message.bot,
                    admin_chat_id=int(settings.admin_chat_id),
                    lead=lead,
                    username=username,
                    group=None,
                )
            else:
                await notify_admin(
                    bot=message.bot,
                    admin_chat_id=int(settings.admin_chat_id),
                    lead=lead,
                    username=username,
                    group=await get_group_by_code(group_id),
                )
    finally:
        await db.close()

    if no_group:
        text = (
            f"😔 Hozircha {level} darajasi uchun\n"
            "bo'sh guruh mavjud emas.\n\n"
            "Admin bilan bog'laning —\n"
            "siz uchun yechim topamiz:"
        )
        await message.answer(text, reply_markup=get_contact_admin_keyboard())
    else:
        group_code = str(data.get("group_code", ""))
        days = str(data.get("days", ""))
        time = str(data.get("time", ""))
        teacher = str(data.get("teacher", ""))
        location = str(data.get("location", ""))
        price = int(data.get("price", 0))
        is_open = bool(data.get("is_open"))
        start_date_raw = data.get("start_date")
        if is_open:
            text = (
                "✅ Ro'yxatdan o'tdingiz!\n\n"
                f"📚 Guruh: {group_code}\n"
                f"📅 Dars kunlari: {days}\n"
                f"🕐 Vaqt: {time}\n"
                f"👨‍🏫 Ustoz: {teacher}\n"
                f"📍 Manzil: {location}\n"
                f"💰 Narx: {price:,} so'm/oy\n\n"
                "📞 Savollar uchun admin\n"
                "bilan bog'laning:"
            )
        else:
            start_date = (
                _format_start_date(str(start_date_raw))
                if start_date_raw
                else ""
            )
            text = (
                "✅ Ro'yxatdan o'tdingiz!\n\n"
                f"📚 Guruh: {group_code}\n"
                f"🗓 1-dars: {start_date}\n"
                f"📅 Dars kunlari: {days}\n"
                f"🕐 Vaqt: {time}\n"
                f"👨‍🏫 Ustoz: {teacher}\n"
                f"📍 Manzil: {location}\n"
                f"💰 Narx: {price:,} so'm/oy\n\n"
                "📞 Savollar uchun admin\n"
                "bilan bog'laning:"
            )
        await message.answer(text, reply_markup=get_contact_admin_keyboard())
    await state.clear()


@router.callback_query(F.data == "contact_admin")
async def contact_admin_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Admin username ni ko'rsatadi.
    Holat tozalanadi.
    """
    settings = load_settings()
    admin_username = settings.admin_username or "admin"
    text = f"👤 Admin: @{admin_username}\nMurojaat qilishingiz mumkin."
    await callback.message.answer(text)
    await callback.answer()
    await state.clear()
