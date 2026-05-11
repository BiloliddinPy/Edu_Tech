"""Seed groups from data/groups.json into SQLite."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from config.settings import load_settings
from database.connection import get_db, init_db
from database.models import Group
from database.repository.group_repo import create_group, get_group_by_code

PRICE_BY_LEVEL = {
    "0dan": 350_000,
    "A1": 350_000,
    "A2": 400_000,
    "B1": 450_000,
    "B2": 500_000,
    "C1": 550_000,
}


def _load_groups_json() -> dict[str, list[dict]]:
    """Load groups data from data/groups.json."""
    base_dir = Path(__file__).resolve().parent.parent
    path = base_dir / "data" / "groups.json"
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data


async def _seed_groups() -> tuple[int, int]:
    """Insert new groups into DB; return (inserted, skipped)."""
    settings = load_settings()
    if not settings.db_name:
        raise RuntimeError("DB_NAME is not configured.")

    await init_db()

    data = _load_groups_json()
    inserted = 0
    skipped = 0

    db = await get_db()
    try:
        for level, groups in data.items():
            for item in groups:
                group_code = str(item.get("id", "")).strip()
                if not group_code:
                    continue

                existing = await get_group_by_code(db, group_code)
                if existing is not None:
                    skipped += 1
                    continue

                group = Group(
                    id=None,
                    group_code=group_code,
                    level=str(level),
                    days=str(item.get("days", "")),
                    time=str(item.get("time", "")),
                    teacher=str(item.get("teacher", "Aziza Karimova")),
                    location=str(item.get("location", "Chilonzor 5, 3-qavat")),
                    price=int(PRICE_BY_LEVEL.get(str(level), item.get("price", 0))),
                    max_students=int(item.get("max_students", 0)),
                    current_students=int(item.get("current_students", 0)),
                    is_open=bool(item.get("is_open", True)),
                    start_date=item.get("start_date"),
                    description=str(item.get("description", "")),
                )
                await create_group(db, group)
                inserted += 1
    finally:
        await db.close()

    return inserted, skipped


async def main() -> None:
    """Run the seed process."""
    inserted, skipped = await _seed_groups()
    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    asyncio.run(main())
