"""Smoke checks: imports & FastAPI app construction (no network)."""
from __future__ import annotations

import os

os.environ.setdefault("BOT_TOKEN", "123456789:AABBCCDDEEFFGGHHIIJJKKLLMMNNOOPPQQRRSS")
os.environ.setdefault("WEBHOOK_BASE_URL", "https://example.invalid")
os.environ.setdefault("WEBHOOK_SECRET", "x" * 16)
os.environ.setdefault("POSTGRES_DB", "test")
os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("INTERNAL_API_TOKEN", "test-internal")


def test_settings_load() -> None:
    from app.config import get_settings

    s = get_settings()
    assert s.bot_token  # non-empty
    assert s.webhook_url.endswith("/telegram/webhook")


def test_models_register() -> None:
    from app.db.base import Base
    from app.db import models  # noqa: F401

    assert "users" in Base.metadata.tables
    assert "doctor_patients" in Base.metadata.tables


def test_dispatcher_builds() -> None:
    from app.bot.bot import build_dispatcher

    dp = build_dispatcher()
    assert dp is not None
