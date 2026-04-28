from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from aiogram import Bot
from aiogram.types import BotCommand, BotCommandScopeAllPrivateChats, MenuButtonCommands
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.bot.bot import build_bot, build_dispatcher
from app.bot.webhook import build_webhook_router
from app.config import get_settings
from app.internal.api import build_internal_router
from app.logging import configure_logging

log = logging.getLogger("vitaltrack-doctor")

_COMMANDS = [
    BotCommand(command="start",     description="Начать / меню"),
    BotCommand(command="myid",      description="Мой Telegram ID"),
    BotCommand(command="help",      description="Справка по командам"),
    BotCommand(command="cancel",    description="Отменить ввод"),
    BotCommand(command="forget_me", description="Удалить мой профиль"),
]


async def _setup_bot_menu(bot: Bot) -> None:
    try:
        await bot.set_my_commands(_COMMANDS, scope=BotCommandScopeAllPrivateChats())
        await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
        log.info("Bot command menu configured (%d commands)", len(_COMMANDS))
    except Exception as exc:
        log.warning("Failed to set bot commands: %s", exc)


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    bot = build_bot()
    dp = build_dispatcher()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await bot.set_webhook(
            url=settings.webhook_url,
            secret_token=settings.webhook_secret,
            drop_pending_updates=True,
            allowed_updates=dp.resolve_used_update_types(),
        )
        log.info("Webhook set: %s", settings.webhook_url)
        await _setup_bot_menu(bot)
        try:
            yield
        finally:
            try:
                await bot.delete_webhook(drop_pending_updates=False)
            except Exception:
                pass
            await bot.session.close()

    app = FastAPI(title="VitalTrack Doctor", lifespan=lifespan)
    app.state.bot = bot
    app.state.dispatcher = dp

    app.include_router(
        build_webhook_router(bot, dp, settings.webhook_path, settings.webhook_secret)
    )
    app.include_router(build_internal_router())

    @app.get("/healthz")
    async def healthz() -> JSONResponse:
        return JSONResponse({"ok": True, "service": "doctor"})

    return app


app = create_app()
