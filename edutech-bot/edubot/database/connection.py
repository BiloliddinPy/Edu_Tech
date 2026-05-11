"""Database connection helpers for SQLite (async via aiosqlite)."""

from __future__ import annotations

import aiosqlite

from config.settings import load_settings


async def get_db() -> aiosqlite.Connection:
    """DB ga ulanish qaytaradi."""
    settings = load_settings()
    db = await aiosqlite.connect(settings.db_name)
    await db.execute("PRAGMA foreign_keys = ON;")
    return db


async def init_db() -> None:
    """Jadvallarni yaratadi (CREATE TABLE IF NOT EXISTS)."""
    db = await get_db()
    try:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL UNIQUE,
                username TEXT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                level TEXT NOT NULL,
                group_id TEXT NOT NULL,
                payment_status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                level TEXT NOT NULL,
                group_id TEXT NOT NULL,
                amount INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'new',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_code TEXT NOT NULL UNIQUE,
                level TEXT NOT NULL,
                days TEXT NOT NULL,
                time TEXT NOT NULL,
                teacher TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                price INTEGER NOT NULL DEFAULT 0,
                description TEXT NOT NULL DEFAULT '',
                max_students INTEGER NOT NULL,
                current_students INTEGER NOT NULL DEFAULT 0,
                is_open INTEGER NOT NULL DEFAULT 1,
                start_date TEXT
            );
            """
        )
        cursor = await db.execute("PRAGMA table_info(students);")
        columns = [row[1] for row in await cursor.fetchall()]
        if "username" not in columns:
            await db.execute("ALTER TABLE students ADD COLUMN username TEXT;")
        cursor = await db.execute("PRAGMA table_info(groups);")
        group_columns = [row[1] for row in await cursor.fetchall()]
        if "teacher" not in group_columns:
            await db.execute(
                "ALTER TABLE groups ADD COLUMN teacher TEXT NOT NULL DEFAULT '';"
            )
        if "location" not in group_columns:
            await db.execute(
                "ALTER TABLE groups ADD COLUMN location TEXT NOT NULL DEFAULT '';"
            )
        if "price" not in group_columns:
            await db.execute(
                "ALTER TABLE groups ADD COLUMN price INTEGER NOT NULL DEFAULT 0;"
            )
        if "description" not in group_columns:
            await db.execute(
                "ALTER TABLE groups ADD COLUMN description TEXT NOT NULL DEFAULT '';"
            )
        await db.commit()
    finally:
        await db.close()
