from __future__ import annotations

from fastapi import Header, HTTPException, status

from app.config import get_settings


async def require_internal_token(
    authorization: str | None = Header(default=None),
) -> None:
    """FastAPI dependency: gate /api/* on shared internal bearer token."""
    expected = f"Bearer {get_settings().internal_api_token}"
    if not authorization or authorization != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="bad internal token",
        )
