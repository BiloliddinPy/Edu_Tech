"""Application settings loaded from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Settings:
    """Configuration values loaded from the .env file."""

    bot_token: str
    admin_chat_id: Optional[int]
    admin_username: Optional[str]
    center_name: str
    card_number: str
    card_holder: str
    db_name: str


def load_settings() -> Settings:
    """Load settings from the .env file and return a Settings instance."""
    base_dir = Path(__file__).resolve().parent.parent
    env_path = base_dir / ".env"
    load_dotenv(dotenv_path=env_path)

    bot_token = os.getenv("BOT_TOKEN", "")
    admin_chat_id_raw = os.getenv("ADMIN_CHAT_ID")
    admin_chat_id = int(admin_chat_id_raw) if admin_chat_id_raw else None
    admin_username = os.getenv("ADMIN_USERNAME")
    center_name = os.getenv("CENTER_NAME", "")
    card_number = os.getenv("CARD_NUMBER", "")
    card_holder = os.getenv("CARD_HOLDER", "")
    db_name = os.getenv("DB_NAME", "edubot.db")

    return Settings(
        bot_token=bot_token,
        admin_chat_id=admin_chat_id,
        admin_username=admin_username,
        center_name=center_name,
        card_number=card_number,
        card_holder=card_holder,
        db_name=db_name,
    )
