from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.db.models import User

router = Router(name="commands")


_HELP_TEXT = (
    "Команды:\n"
    "• /start — начать / показать меню\n"
    "• /myid — мой Telegram ID\n"
    "• /help — эта справка\n"
    "• /cancel — отменить ввод\n"
    "• /forget_me — удалить мой профиль\n\n"
    "Phase 0 — каркас. Список пациентов, инвайты и отчёты появятся в следующих фазах."
)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(_HELP_TEXT)


@router.message(Command("myid"))
async def cmd_myid(message: Message, user: User) -> None:
    await message.answer(f"Ваш Telegram ID: <code>{user.telegram_id}</code>")


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменено.")
