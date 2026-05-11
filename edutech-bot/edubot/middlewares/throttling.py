from typing import Any, Awaitable, Callable
import time
from aiogram import BaseMiddleware
from aiogram.types import Message


class ThrottlingMiddleware(BaseMiddleware):
    """Foydalanuvchi spam qilishini oldini oladi."""

    def __init__(self, rate_limit: float = 0.5) -> None:
        self.rate_limit = rate_limit
        self.users: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        user_id = event.from_user.id
        now = time.time()

        if user_id in self.users:
            if now - self.users[user_id] < self.rate_limit:
                return

        self.users[user_id] = now
        return await handler(event, data)
