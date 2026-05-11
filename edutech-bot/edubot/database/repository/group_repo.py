"""Group repository functions (DB access only)."""

from __future__ import annotations

from typing import Optional

import aiosqlite

from database.models import Group


def _row_to_group(row: aiosqlite.Row) -> Group:
    """Convert a DB row to a Group dataclass."""
    return Group(
        id=row["id"],
        group_code=row["group_code"],
        level=row["level"],
        days=row["days"],
        time=row["time"],
        teacher=row["teacher"],
        location=row["location"],
        price=row["price"],
        max_students=row["max_students"],
        current_students=row["current_students"],
        is_open=bool(row["is_open"]),
        start_date=row["start_date"],
        description=row["description"],
    )


async def get_groups_by_level(
    db: aiosqlite.Connection, level: str
) -> list[Group]:
    """Darajaga mos guruhlarni qaytaradi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute(
        "SELECT * FROM groups WHERE level = ? ORDER BY id ASC;",
        (level,),
    )
    rows = await cursor.fetchall()
    return [_row_to_group(row) for row in rows]


async def get_group_by_code(
    db: aiosqlite.Connection, group_code: str
) -> Optional[Group]:
    """Group code bo'yicha guruh topadi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute(
        "SELECT * FROM groups WHERE group_code = ? LIMIT 1;",
        (group_code,),
    )
    row = await cursor.fetchone()
    return _row_to_group(row) if row else None


async def create_group(db: aiosqlite.Connection, group: Group) -> int:
    """Yangi guruh yaratadi, id qaytaradi."""
    cursor = await db.execute(
        """
        INSERT INTO groups (
            group_code, level, days, time, teacher, location, price, description,
            max_students, current_students, is_open, start_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            group.group_code,
            group.level,
            group.days,
            group.time,
            group.teacher,
            group.location,
            group.price,
            group.description,
            group.max_students,
            group.current_students,
            1 if group.is_open else 0,
            group.start_date,
        ),
    )
    await db.commit()
    return int(cursor.lastrowid)


async def update_group_students(
    db: aiosqlite.Connection, group_code: str, count: int
) -> None:
    """Guruhdagi o'quvchilar sonini yangilaydi."""
    await db.execute(
        "UPDATE groups SET current_students = ? WHERE group_code = ?;",
        (count, group_code),
    )
    await db.commit()
