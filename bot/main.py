import asyncio
import logging
import sys
from bot.middlewares.deps import ConfigMiddleware, DatabaseMiddleware, SubscriptionMiddleware

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import Config
from bot.database.db import Database
from bot.handlers import admin, bonus, order, payment, start, user
from bot.middlewares.deps import ConfigMiddleware, DatabaseMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def main() -> None:
    config = Config.from_env()
    db = Database(config.database_path)

    await db.connect()
    logger.info("Ma'lumotlar bazasi ulandi: %s", config.database_path)

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.middleware(DatabaseMiddleware(db))
    dp.callback_query.middleware(DatabaseMiddleware(db))
    dp.message.middleware(
        ConfigMiddleware(config.admin_ids, config.payment_channel)
    )
    dp.callback_query.middleware(
        ConfigMiddleware(config.admin_ids, config.payment_channel)
    )
    dp.message.middleware(SubscriptionMiddleware(db))          # ←
    dp.callback_query.middleware(SubscriptionMiddleware(db))   # ←

    dp.include_routers(
        payment.router,
        start.router,
        user.router,
        bonus.router,
        order.router,
        admin.router,
    )

    logger.info("Bot ishga tushmoqda...")
    try:
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()
        logger.info("Bot to'xtatildi.")


if __name__ == "__main__":
    asyncio.run(main())