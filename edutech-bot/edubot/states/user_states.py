"""FSM states used during the user registration flow."""

from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """States used during the user registration flow."""

    waiting_for_name: State = State()
    waiting_for_level: State = State()
    waiting_for_group: State = State()
    waiting_for_phone: State = State()
