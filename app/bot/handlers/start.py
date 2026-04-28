from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.services.users import UserService

router = Router(name="start")


_CONSENT_TEXT = (
    "👋 Здравствуйте! Это <b>VitalTrack — кабинет врача</b>.\n\n"
    "Здесь вы получаете отчёты и алерты по своим пациентам, "
    "приглашаете новых пациентов и коллег. Медицинские данные "
    "хранятся в личных кабинетах пациентов и доступны только "
    "тем врачам, которым пациент это разрешил.\n\n"
    "Чтобы начать, подтвердите согласие на обработку служебных данных."
)


def _consent_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Согласен", callback_data="consent:yes")],
            [InlineKeyboardButton(text="❌ Не согласен", callback_data="consent:no")],
        ]
    )


def _menu_text(user: User) -> str:
    return (
        f"Кабинет врача. Telegram ID: <code>{user.telegram_id}</code>.\n"
        "Phase 0 — список пациентов и инвайты добавим в Фазе 1."
    )


@router.message(CommandStart())
async def cmd_start(message: Message, user: User, session: AsyncSession) -> None:
    if user.consent_at is None:
        await message.answer(_CONSENT_TEXT, reply_markup=_consent_kb())
        return
    await message.answer(_menu_text(user))


@router.callback_query(F.data == "consent:yes")
async def on_consent_yes(
    cq: CallbackQuery, user: User, session: AsyncSession
) -> None:
    if user.consent_at is None:
        await UserService(session).grant_consent(user)
    await cq.message.edit_text("Спасибо! Согласие сохранено.")
    await cq.message.answer(_menu_text(user))
    await cq.answer()


@router.callback_query(F.data == "consent:no")
async def on_consent_no(cq: CallbackQuery) -> None:
    await cq.message.edit_text(
        "Без согласия я не могу хранить ваши служебные данные. "
        "Когда передумаете — наберите /start."
    )
    await cq.answer()


@router.message(Command("forget_me"))
async def cmd_forget(message: Message, user: User, session: AsyncSession) -> None:
    await UserService(session).forget(user)
    await message.answer(
        "Согласие отозвано, ваш профиль помечен к удалению. "
        "Привязанные пациенты сохраняют свои данные у себя. "
        "Чтобы вернуться — наберите /start."
    )
