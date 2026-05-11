"""Database models represented as plain dataclasses (no ORM)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class Student:
    """Student entity stored in the `students` table."""

    id: Optional[int]
    telegram_id: int
    username: Optional[str]
    name: str
    phone: str
    level: str
    group_id: str
    payment_status: str  # "pending", "confirmed", "rejected"
    created_at: str


@dataclass(slots=True)
class Lead:
    """Lead entity stored in the `leads` table."""

    id: Optional[int]
    telegram_id: int
    name: str
    phone: str
    level: str
    group_id: str
    amount: int
    status: str  # "new", "confirmed", "rejected", "enrolled", "waiting", "seen"
    created_at: str


@dataclass(slots=True)
class Group:
    """Group entity stored in the `groups` table."""

    id: Optional[int]
    group_code: str
    level: str
    days: str
    time: str
    teacher: str
    location: str
    price: int
    max_students: int
    current_students: int
    is_open: bool
    start_date: Optional[str]
    description: str = ""
