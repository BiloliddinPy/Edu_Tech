"""Group-related business logic based on SQLite data."""

from __future__ import annotations

from typing import Optional

from database.connection import get_db
from database.models import Group
from database.repository.group_repo import get_group_by_code as _get_group_by_code
from database.repository.group_repo import get_groups_by_level as _get_groups_by_level


async def get_groups_by_level(level: str) -> list[Group]:
    """Darajaga mos guruhlarni qaytaradi."""
    db = await get_db()
    try:
        return await _get_groups_by_level(db, level)
    finally:
        await db.close()


async def get_group_by_code(group_code: str) -> Optional[Group]:
    """Group code bo'yicha guruh topadi."""
    db = await get_db()
    try:
        return await _get_group_by_code(db, group_code)
    finally:
        await db.close()
