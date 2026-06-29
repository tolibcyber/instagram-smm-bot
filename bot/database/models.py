from dataclasses import dataclass
from datetime import date, datetime
from typing import Any


@dataclass
class User:
    id: int
    username: str | None
    full_name: str
    balance: int
    last_daily_bonus: date | None
    created_at: datetime


@dataclass
class Service:
    id: int
    slug: str
    title: str
    emoji: str
    description: str
    min_quantity: int
    secret_day_bonus: int
    is_active: bool
    sort_order: int


@dataclass
class PriceTier:
    id: int
    service_id: int
    quantity: int
    price: int
    label: str
    is_active: bool
    sort_order: int


@dataclass
class Order:
    id: int
    user_id: int
    service_id: int
    tier_id: int
    quantity: int
    price: int
    bonus_quantity: int
    instagram_target: str
    status: str
    admin_note: str | None
    created_at: datetime


@dataclass
class Setting:
    key: str
    value: str


DEFAULT_SERVICES: list[dict[str, Any]] = [
    {
        "slug": "obunachi",
        "title": "Obunachi",
        "emoji": "👥",
        "description": "Bez minus (sifatli) Instagram obunachilari",
        "min_quantity": 500,
        "secret_day_bonus": 500,
        "sort_order": 1,
        "tiers": [
            (500, 12_500, "500 ta"),
            (1_000, 25_000, "1 000 ta"),
            (2_000, 50_000, "2 000 ta"),
            (3_000, 75_000, "3 000 ta"),
            (5_000, 125_000, "5 000 ta"),
        ],
    },
    {
        "slug": "like",
        "title": "Like",
        "emoji": "❤️",
        "description": "Postlaringizga tez va xavfsiz like",
        "min_quantity": 500,
        "secret_day_bonus": 500,
        "sort_order": 2,
        "tiers": [
            (500, 8_000, "500 ta"),
            (1_000, 15_000, "1 000 ta"),
            (2_000, 28_000, "2 000 ta"),
            (3_000, 40_000, "3 000 ta"),
            (5_000, 65_000, "5 000 ta"),
        ],
    },
    {
        "slug": "prosmotr",
        "title": "Prosmotr",
        "emoji": "👁",
        "description": "Reels va videolarga ko'rishlar",
        "min_quantity": 500,
        "secret_day_bonus": 500,
        "sort_order": 3,
        "tiers": [
            (500, 5_000, "500 ta"),
            (1_000, 9_000, "1 000 ta"),
            (2_000, 17_000, "2 000 ta"),
            (3_000, 24_000, "3 000 ta"),
            (5_000, 38_000, "5 000 ta"),
        ],
    },
]

DEFAULT_SETTINGS: dict[str, str] = {
    "daily_bonus_amount": "100",
    "secret_day_bonus_obunachi": "500",
    "secret_day_week": "",  # ISO week: "2026-W26"
    "secret_day_index": "",  # 0=Mon .. 6=Sun
    "required_channel": "@TolibTokyo",   # Majburiy obuna kanali
    "secret_channel": "",                # Maxfiy kanal (ixtiyoriy)
}

ORDER_STATUSES = {
    "pending": "⏳ Kutilmoqda",
    "processing": "🔄 Jarayonda",
    "completed": "✅ Bajarildi",
    "cancelled": "❌ Bekor qilindi",
}
