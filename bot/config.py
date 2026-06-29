import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: tuple[int, ...]
    database_path: Path
    payment_channel: str | None

    @classmethod
    def from_env(cls) -> "Config":
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise ValueError("BOT_TOKEN .env faylida ko'rsatilmagan")

        raw_admins = os.getenv("ADMIN_IDS", "")
        admin_ids = tuple(
            int(x.strip())
            for x in raw_admins.split(",")
            if x.strip().isdigit()
        )
        if not admin_ids:
            raise ValueError("ADMIN_IDS .env faylida kamida bitta ID bo'lishi kerak")

        db_path = Path(os.getenv("/DATABASE_PATH", "data/bot.db"))
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path

        channel = os.getenv("PAYMENT_CHANNEL", "").strip() or None

        return cls(
            bot_token=token,
            admin_ids=admin_ids,
            database_path=db_path,
            payment_channel=channel,
        )
