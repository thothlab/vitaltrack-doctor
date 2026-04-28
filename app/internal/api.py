"""Private REST API consumed by the patient service.

All endpoints are gated by `INTERNAL_API_TOKEN` (Authorization: Bearer …).
Stub for Phase 0 — concrete endpoints arrive in Phase 1 (invites) and
Phase 3 (notifications).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.utils.auth import require_internal_token


def build_internal_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["internal"])

    @router.get("/ping", dependencies=[Depends(require_internal_token)])
    async def ping() -> dict:
        return {"ok": True, "service": "doctor"}

    return router
