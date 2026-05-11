from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from keyboards.reply import get_remove_keyboard

router = Router()


@router.message(Command("cancel"))
async def cancel_handler(message: Message, state: FSMContext) -> None:
    """
    /cancel bosilganda:
    Holatni tozalaydi.
    Keyboardni olib tashlaydi.
    "Bekor qilindi" xabari yuboradi.
    """
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=get_remove_keyboard())
