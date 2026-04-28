from __future__ import annotations

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db.models import User
from app.repositories.users import UserRepository
from app.utils.time import now_utc


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)
        self.settings = get_settings()

    async def ensure_user(
        self,
        telegram_id: int,
        username: Optional[str],
        full_name: Optional[str],
    ) -> User:
        return await self.repo.upsert_from_telegram(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            timezone=self.settings.app_timezone,
        )

    async def grant_consent(self, user: User) -> None:
        await self.repo.set_consent(user, now_utc())

    async def forget(self, user: User) -> None:
        await self.repo.soft_delete(user, now_utc())

    async def by_telegram(self, telegram_id: int) -> Optional[User]:
        return await self.repo.by_telegram(telegram_id)
