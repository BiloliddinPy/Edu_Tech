"""Student repository functions (DB access only)."""

from __future__ import annotations

from typing import Optional

import aiosqlite

from database.models import Student


def _row_to_student(row: aiosqlite.Row) -> Student:
    """Convert a DB row to a Student dataclass."""
    return Student(
        id=row["id"],
        telegram_id=row["telegram_id"],
        username=row["username"],
        name=row["name"],
        phone=row["phone"],
        level=row["level"],
        group_id=row["group_id"],
        payment_status=row["payment_status"],
        created_at=row["created_at"],
    )


async def create_student(db: aiosqlite.Connection, student: Student) -> int:
    """Yangi o'quvchi yaratadi, id qaytaradi."""
    cursor = await db.execute(
        """
        INSERT INTO students (
            telegram_id, username, name, phone, level, group_id, payment_status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            student.telegram_id,
            student.username,
            student.name,
            student.phone,
            student.level,
            student.group_id,
            student.payment_status,
            student.created_at,
        ),
    )
    await db.commit()
    return int(cursor.lastrowid)


async def get_student_by_telegram_id(
    db: aiosqlite.Connection, telegram_id: int
) -> Optional[Student]:
    """Telegram ID bo'yicha o'quvchi topadi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute(
        "SELECT * FROM students WHERE telegram_id = ? LIMIT 1;",
        (telegram_id,),
    )
    row = await cursor.fetchone()
    return _row_to_student(row) if row else None


async def update_payment_status(
    db: aiosqlite.Connection, student_id: int, status: str
) -> None:
    """To'lov holatini yangilaydi."""
    await db.execute(
        "UPDATE students SET payment_status = ? WHERE id = ?;",
        (status, student_id),
    )
    await db.commit()


async def get_all_students(db: aiosqlite.Connection) -> list[Student]:
    """Barcha o'quvchilarni qaytaradi."""
    db.row_factory = aiosqlite.Row
    cursor = await db.execute("SELECT * FROM students ORDER BY id DESC;")
    rows = await cursor.fetchall()
    return [_row_to_student(row) for row in rows]
