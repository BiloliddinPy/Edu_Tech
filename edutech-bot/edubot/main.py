import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import load_settings
from database.connection import init_db
from handlers import admin, common, registration, start
from middlewares.throttling import ThrottlingMiddleware
from services.notification_service import send_monthly_reminder


async def main() -> None:
    """Botni ishga tushiradi."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    settings = load_settings()

    await init_db()

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    scheduler = AsyncIOScheduler()

    dp.message.middleware(ThrottlingMiddleware())

    dp.include_router(start.router)
    dp.include_router(registration.router)
    dp.include_router(admin.router)
    dp.include_router(common.router)

    await bot.delete_webhook(drop_pending_updates=True)

    logging.info(f"Bot ishga tushdi: {settings.center_name}")

    try:
        scheduler.add_job(
            send_monthly_reminder,
            CronTrigger(day=1, hour=9, minute=0),
            kwargs={
                "bot": bot,
                "card_number": settings.card_number,
                "card_holder": settings.card_holder,
                "admin_username": settings.admin_username,
            },
        )
        scheduler.start()
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
