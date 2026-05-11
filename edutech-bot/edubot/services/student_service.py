"""Student-related business logic (registration decisions)."""

from __future__ import annotations

from datetime import datetime, timezone

import aiosqlite

from database.models import Lead
from database.repository.lead_repo import create_lead, update_lead_status


async def register_student(
    db: aiosqlite.Connection,
    telegram_id: int,
    name: str,
    phone: str,
    level: str,
    group_id: str,
    status: str,
) -> Lead:
    """
    Yangi o'quvchini ro'yxatdan o'tkazadi.
    Lead yaratadi.
    Lead qaytaradi.
    """
    created_at = datetime.now(timezone.utc).isoformat()
    lead = Lead(
        id=None,
        telegram_id=telegram_id,
        name=name,
        phone=phone,
        level=level,
        group_id=group_id,
        amount=0,
        status=status,
        created_at=created_at,
    )
    lead_id = await create_lead(db, lead)
    return Lead(
        id=lead_id,
        telegram_id=lead.telegram_id,
        name=lead.name,
        phone=lead.phone,
        level=lead.level,
        group_id=lead.group_id,
        amount=lead.amount,
        status=lead.status,
        created_at=lead.created_at,
    )


async def confirm_lead(db: aiosqlite.Connection, lead_id: int) -> None:
    """
    So'rovni tasdiqlaydi.
    Lead status → confirmed.
    """
    await update_lead_status(db, lead_id, "confirmed")


async def reject_lead(db: aiosqlite.Connection, lead_id: int) -> None:
    """
    So'rovni rad etadi.
    Lead status → rejected.
    """
    await update_lead_status(db, lead_id, "rejected")
