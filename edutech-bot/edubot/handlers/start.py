"""Start command handler."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from config.constants import MESSAGES
from states.user_states import RegistrationStates

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext) -> None:
    """
    /start bosilganda:
    1. Holatni tozalaydi
    2. Xush kelibsiz xabari yuboradi
    3. Ism so'raydi
    4. waiting_for_name holatiga o'tadi
    """
    await state.clear()
    await message.answer(MESSAGES["welcome"])
    await message.answer(MESSAGES["ask_name"], parse_mode="Markdown")
    await state.set_state(RegistrationStates.waiting_for_name)
