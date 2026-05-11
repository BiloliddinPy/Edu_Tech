"""Lead repository functions (DB access only)."""

from __future__ import annotations

from typing import Optional

import aiosqlite

from database.models import Lead


def _row_to_lead(row: aiosqlite.Row) -> Lead:
    """Convert a DB row to a Lead dataclass."""
    return Lead(
        id=row["id"],
        telegram_id=row["telegram_id"],
        name=row["name"],
        phone=row["phone"],
        level=row["level"],
        group_id=row["group_id"],
        amount=row["amount"],
        status=row["status"],
        created_at=row["created_at"],
    )


async def create_lead(db: aiosqlite.Connection, lead: Lead) -> int:
    """Yangi lead yaratadi, id qaytaradi."""
    cursor = await db.execute(
        """
        INSERT INTO leads (
            telegram_id, name, phone, level, group_id, amount, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            lead.telegram_id,
            lead.name,
            lead.phone,
            lead.level,
            lead.group_id,
            lead.amount,
            lead.status,
            lead.created_at,
        ),
    )
    await db.commit()
    return int(cursor.lastrowid)


async def get_lead_by_id(
    db: aiosqlite.Connection, lead_id: int
) -> Optional[Lead]:
    """ID bo'yicha lead topadi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute(
        "SELECT * FROM leads WHERE id = ? LIMIT 1;",
        (lead_id,),
    )
    row = await cursor.fetchone()
    return _row_to_lead(row) if row else None


async def update_lead_status(
    db: aiosqlite.Connection, lead_id: int, status: str
) -> None:
    """Lead statusini yangilaydi: new/confirmed/rejected/enrolled/waiting/seen."""
    await db.execute(
        "UPDATE leads SET status = ? WHERE id = ?;",
        (status, lead_id),
    )
    await db.commit()


async def get_leads_by_status(db: aiosqlite.Connection, status: str) -> list[Lead]:
    """Status bo'yicha leadlarni qaytaradi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute(
        "SELECT * FROM leads WHERE status = ? ORDER BY id DESC;",
        (status,),
    )
    rows = await cursor.fetchall()
    return [_row_to_lead(row) for row in rows]
