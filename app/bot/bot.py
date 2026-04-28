from __future__ import annotations

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage

from app.bot.middlewares.db import DBSessionMiddleware
from app.bot.middlewares.user import UserMiddleware
from app.config import get_settings


def build_bot() -> Bot:
    settings = get_settings()
    return Bot(
        settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def build_dispatcher() -> Dispatcher:
    settings = get_settings()
    storage = RedisStorage.from_url(settings.redis_url)
    dp = Dispatcher(storage=storage)

    dp.update.middleware(DBSessionMiddleware())
    dp.update.middleware(UserMiddleware())

    from app.bot.handlers import commands, start

    for router in (start.router, commands.router):
        dp.include_router(router)

    return dp
