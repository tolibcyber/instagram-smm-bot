import json
from datetime import date, datetime, timedelta
from pathlib import Path

import aiosqlite

from bot.database.models import (
    DEFAULT_SERVICES,
    DEFAULT_SETTINGS,
    Order,
    PriceTier,
    Service,
    User,
)


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._create_tables()
        await self._seed_defaults()
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if not self._conn:
            raise RuntimeError("Database ulanmagan")
        return self._conn

    async def _create_tables(self) -> None:
        await self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT NOT NULL DEFAULT '',
                balance INTEGER NOT NULL DEFAULT 0,
                last_daily_bonus TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                emoji TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                min_quantity INTEGER NOT NULL DEFAULT 500,
                secret_day_bonus INTEGER NOT NULL DEFAULT 500,
                is_active INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS price_tiers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price INTEGER NOT NULL,
                label TEXT NOT NULL DEFAULT '',
                is_active INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                service_id INTEGER NOT NULL,
                tier_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price INTEGER NOT NULL,
                bonus_quantity INTEGER NOT NULL DEFAULT 0,
                instagram_target TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                admin_note TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (service_id) REFERENCES services(id),
                FOREIGN KEY (tier_id) REFERENCES price_tiers(id)
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS balance_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                reason TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """
        )

    async def _seed_defaults(self) -> None:
        for key, value in DEFAULT_SETTINGS.items():
            await self.conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value),
            )

        for svc in DEFAULT_SERVICES:
            cursor = await self.conn.execute(
                "SELECT id FROM services WHERE slug = ?",
                (svc["slug"],),
            )
            row = await cursor.fetchone()
            if row:
                continue

            cursor = await self.conn.execute(
                """
                INSERT INTO services
                (slug, title, emoji, description, min_quantity, secret_day_bonus, sort_order)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    svc["slug"],
                    svc["title"],
                    svc["emoji"],
                    svc["description"],
                    svc["min_quantity"],
                    svc["secret_day_bonus"],
                    svc["sort_order"],
                ),
            )
            service_id = cursor.lastrowid

            for idx, (qty, price, label) in enumerate(svc["tiers"], start=1):
                await self.conn.execute(
                    """
                    INSERT INTO price_tiers
                    (service_id, quantity, price, label, sort_order)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (service_id, qty, price, label, idx),
                )

        await self._ensure_secret_day()

    async def _ensure_secret_day(self) -> None:
        today = date.today()
        iso_week = today.strftime("%G-W%V")

        week = await self.get_setting("secret_day_week")
        if week == iso_week:
            return

        import random

        secret_index = str(random.randint(0, 6))
        await self.set_setting("secret_day_week", iso_week)
        await self.set_setting("secret_day_index", secret_index)

    # ── Settings ──────────────────────────────────────────────

    async def get_setting(self, key: str, default: str = "") -> str:
        cursor = await self.conn.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        row = await cursor.fetchone()
        return row["value"] if row else default

    async def set_setting(self, key: str, value: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
        await self.conn.commit()

    async def get_daily_bonus_amount(self) -> int:
        return int(await self.get_setting("daily_bonus_amount", "100"))

    async def is_secret_day(self) -> bool:
        await self._ensure_secret_day()
        idx = await self.get_setting("secret_day_index", "-1")
        if not idx.isdigit():
            return False
        return date.today().weekday() == int(idx)

    async def get_secret_day_name(self) -> str:
        names = [
            "Dushanba",
            "Seshanba",
            "Chorshanba",
            "Payshanba",
            "Juma",
            "Shanba",
            "Yakshanba",
        ]
        idx = await self.get_setting("secret_day_index", "0")
        if idx.isdigit() and 0 <= int(idx) <= 6:
            return names[int(idx)]
        return "Noma'lum"

    # ── Users ─────────────────────────────────────────────────

    async def get_or_create_user(
        self, user_id: int, username: str | None, full_name: str
    ) -> User:
        cursor = await self.conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            if username and row["username"] != username:
                await self.conn.execute(
                    "UPDATE users SET username = ? WHERE id = ?",
                    (username, user_id),
                )
                await self.conn.commit()
            return self._row_to_user(row)

        now = datetime.utcnow().isoformat()
        await self.conn.execute(
            """
            INSERT INTO users (id, username, full_name, balance, created_at)
            VALUES (?, ?, ?, 0, ?)
            """,
            (user_id, username, full_name, now),
        )
        await self.conn.commit()
        return await self.get_user(user_id)

    async def get_user(self, user_id: int) -> User | None:
        cursor = await self.conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return self._row_to_user(row) if row else None

    def _row_to_user(self, row: aiosqlite.Row) -> User:
        last_bonus = row["last_daily_bonus"]
        return User(
            id=row["id"],
            username=row["username"],
            full_name=row["full_name"],
            balance=row["balance"],
            last_daily_bonus=date.fromisoformat(last_bonus) if last_bonus else None,
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    async def add_balance(self, user_id: int, amount: int, reason: str) -> int:
        await self.conn.execute(
            "UPDATE users SET balance = balance + ? WHERE id = ?",
            (amount, user_id),
        )
        await self.conn.execute(
            """
            INSERT INTO balance_logs (user_id, amount, reason, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, amount, reason, datetime.utcnow().isoformat()),
        )
        await self.conn.commit()
        user = await self.get_user(user_id)
        return user.balance if user else 0

    async def deduct_balance(self, user_id: int, amount: int, reason: str) -> bool:
        user = await self.get_user(user_id)
        if not user or user.balance < amount:
            return False
        await self.conn.execute(
            "UPDATE users SET balance = balance - ? WHERE id = ?",
            (amount, user_id),
        )
        await self.conn.execute(
            """
            INSERT INTO balance_logs (user_id, amount, reason, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, -amount, reason, datetime.utcnow().isoformat()),
        )
        await self.conn.commit()
        return True

    async def claim_daily_bonus(self, user_id: int) -> tuple[bool, str, int]:
        user = await self.get_user(user_id)
        if not user:
            return False, "Foydalanuvchi topilmadi", 0

        today = date.today()
        if user.last_daily_bonus == today:
            return False, "Bugungi bonus allaqachon olingan ✅", user.balance

        amount = await self.get_daily_bonus_amount()
        await self.conn.execute(
            "UPDATE users SET last_daily_bonus = ?, balance = balance + ? WHERE id = ?",
            (today.isoformat(), amount, user_id),
        )
        await self.conn.execute(
            """
            INSERT INTO balance_logs (user_id, amount, reason, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, amount, "Kunlik bonus", datetime.utcnow().isoformat()),
        )
        await self.conn.commit()
        new_balance = user.balance + amount
        return True, f"🎁 +{amount:,} so'm bonus olindi!", new_balance

    # ── Services ──────────────────────────────────────────────

    async def get_active_services(self) -> list[Service]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM services
            WHERE is_active = 1
            ORDER BY sort_order, id
            """
        )
        rows = await cursor.fetchall()
        return [self._row_to_service(r) for r in rows]

    async def get_all_services(self) -> list[Service]:
        cursor = await self.conn.execute(
            "SELECT * FROM services ORDER BY sort_order, id"
        )
        rows = await cursor.fetchall()
        return [self._row_to_service(r) for r in rows]

    async def get_service(self, service_id: int) -> Service | None:
        cursor = await self.conn.execute(
            "SELECT * FROM services WHERE id = ?", (service_id,)
        )
        row = await cursor.fetchone()
        return self._row_to_service(row) if row else None

    async def get_service_by_slug(self, slug: str) -> Service | None:
        cursor = await self.conn.execute(
            "SELECT * FROM services WHERE slug = ?", (slug,)
        )
        row = await cursor.fetchone()
        return self._row_to_service(row) if row else None

    def _row_to_service(self, row: aiosqlite.Row) -> Service:
        return Service(
            id=row["id"],
            slug=row["slug"],
            title=row["title"],
            emoji=row["emoji"],
            description=row["description"],
            min_quantity=row["min_quantity"],
            secret_day_bonus=row["secret_day_bonus"],
            is_active=bool(row["is_active"]),
            sort_order=row["sort_order"],
        )

    async def update_service(
        self,
        service_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        min_quantity: int | None = None,
        secret_day_bonus: int | None = None,
        is_active: bool | None = None,
    ) -> None:
        fields: list[str] = []
        values: list[object] = []

        mapping = {
            "title": title,
            "description": description,
            "min_quantity": min_quantity,
            "secret_day_bonus": secret_day_bonus,
            "is_active": int(is_active) if is_active is not None else None,
        }
        for key, val in mapping.items():
            if val is not None:
                fields.append(f"{key} = ?")
                values.append(val)

        if not fields:
            return

        values.append(service_id)
        await self.conn.execute(
            f"UPDATE services SET {', '.join(fields)} WHERE id = ?",
            values,
        )
        await self.conn.commit()

    # ── Price Tiers ───────────────────────────────────────────

    async def get_tiers_for_service(self, service_id: int) -> list[PriceTier]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM price_tiers
            WHERE service_id = ? AND is_active = 1
            ORDER BY sort_order, quantity
            """,
            (service_id,),
        )
        rows = await cursor.fetchall()
        return [self._row_to_tier(r) for r in rows]

    async def get_all_tiers_for_service(self, service_id: int) -> list[PriceTier]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM price_tiers
            WHERE service_id = ?
            ORDER BY sort_order, quantity
            """,
            (service_id,),
        )
        rows = await cursor.fetchall()
        return [self._row_to_tier(r) for r in rows]

    async def get_tier(self, tier_id: int) -> PriceTier | None:
        cursor = await self.conn.execute(
            "SELECT * FROM price_tiers WHERE id = ?", (tier_id,)
        )
        row = await cursor.fetchone()
        return self._row_to_tier(row) if row else None

    def _row_to_tier(self, row: aiosqlite.Row) -> PriceTier:
        return PriceTier(
            id=row["id"],
            service_id=row["service_id"],
            quantity=row["quantity"],
            price=row["price"],
            label=row["label"],
            is_active=bool(row["is_active"]),
            sort_order=row["sort_order"],
        )

    async def update_tier(
        self,
        tier_id: int,
        *,
        quantity: int | None = None,
        price: int | None = None,
        label: str | None = None,
        is_active: bool | None = None,
    ) -> None:
        fields: list[str] = []
        values: list[object] = []

        mapping = {
            "quantity": quantity,
            "price": price,
            "label": label,
            "is_active": int(is_active) if is_active is not None else None,
        }
        for key, val in mapping.items():
            if val is not None:
                fields.append(f"{key} = ?")
                values.append(val)

        if not fields:
            return

        values.append(tier_id)
        await self.conn.execute(
            f"UPDATE price_tiers SET {', '.join(fields)} WHERE id = ?",
            values,
        )
        await self.conn.commit()

    async def add_tier(
        self, service_id: int, quantity: int, price: int, label: str
    ) -> int:
        cursor = await self.conn.execute(
            "SELECT COALESCE(MAX(sort_order), 0) + 1 FROM price_tiers WHERE service_id = ?",
            (service_id,),
        )
        row = await cursor.fetchone()
        sort_order = row[0] if row else 1

        cursor = await self.conn.execute(
            """
            INSERT INTO price_tiers (service_id, quantity, price, label, sort_order)
            VALUES (?, ?, ?, ?, ?)
            """,
            (service_id, quantity, price, label, sort_order),
        )
        await self.conn.commit()
        return cursor.lastrowid or 0

    # ── Orders ────────────────────────────────────────────────

    async def create_order(
        self,
        user_id: int,
        service_id: int,
        tier_id: int,
        quantity: int,
        price: int,
        bonus_quantity: int,
        instagram_target: str,
    ) -> int:
        cursor = await self.conn.execute(
            """
            INSERT INTO orders
            (user_id, service_id, tier_id, quantity, price, bonus_quantity,
             instagram_target, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)
            """,
            (
                user_id,
                service_id,
                tier_id,
                quantity,
                price,
                bonus_quantity,
                instagram_target,
                datetime.utcnow().isoformat(),
            ),
        )
        await self.conn.commit()
        return cursor.lastrowid or 0

    async def get_order(self, order_id: int) -> Order | None:
        cursor = await self.conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        )
        row = await cursor.fetchone()
        return self._row_to_order(row) if row else None

    async def get_user_orders(self, user_id: int, limit: int = 10) -> list[Order]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM orders WHERE user_id = ?
            ORDER BY created_at DESC LIMIT ?
            """,
            (user_id, limit),
        )
        rows = await cursor.fetchall()
        return [self._row_to_order(r) for r in rows]

    async def get_pending_orders(self, limit: int = 20) -> list[Order]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM orders WHERE status IN ('pending', 'processing')
            ORDER BY created_at ASC LIMIT ?
            """,
            (limit,),
        )
        rows = await cursor.fetchall()
        return [self._row_to_order(r) for r in rows]

    async def update_order_status(
        self, order_id: int, status: str, admin_note: str | None = None
    ) -> None:
        if admin_note is not None:
            await self.conn.execute(
                "UPDATE orders SET status = ?, admin_note = ? WHERE id = ?",
                (status, admin_note, order_id),
            )
        else:
            await self.conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status, order_id),
            )
        await self.conn.commit()

    def _row_to_order(self, row: aiosqlite.Row) -> Order:
        return Order(
            id=row["id"],
            user_id=row["user_id"],
            service_id=row["service_id"],
            tier_id=row["tier_id"],
            quantity=row["quantity"],
            price=row["price"],
            bonus_quantity=row["bonus_quantity"],
            instagram_target=row["instagram_target"],
            status=row["status"],
            admin_note=row["admin_note"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    # ── Stats ─────────────────────────────────────────────────

    async def get_stats(self) -> dict[str, int]:
        stats: dict[str, int] = {}
        for query, key in [
            ("SELECT COUNT(*) FROM users", "users"),
            ("SELECT COUNT(*) FROM orders", "orders"),
            (
                "SELECT COUNT(*) FROM orders WHERE status = 'pending'",
                "pending_orders",
            ),
            ("SELECT COALESCE(SUM(price), 0) FROM orders", "total_revenue"),
            (
                "SELECT COALESCE(SUM(price), 0) FROM orders WHERE date(created_at) = date('now')",
                "today_revenue",
            ),
        ]:
            cursor = await self.conn.execute(query)
            row = await cursor.fetchone()
            stats[key] = row[0] if row else 0
        return stats

    async def search_users(self, query: str, limit: int = 10) -> list[User]:
        pattern = f"%{query}%"
        cursor = await self.conn.execute(
            """
            SELECT * FROM users
            WHERE CAST(id AS TEXT) LIKE ? OR username LIKE ?
            ORDER BY created_at DESC LIMIT ?
            """,
            (pattern, pattern, limit),
        )
        rows = await cursor.fetchall()
        return [self._row_to_user(r) for r in rows]

    async def get_top_users(self, limit: int = 10) -> list[dict[str, object]]:
        cursor = await self.conn.execute(
            """
            SELECT
                u.id,
                u.full_name,
                u.username,
                COUNT(o.id) AS order_count,
                COALESCE(SUM(o.price), 0) AS total_spent
            FROM users u
            INNER JOIN orders o ON o.user_id = u.id AND o.status = 'completed'
            GROUP BY u.id
            ORDER BY order_count DESC, total_spent DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = await cursor.fetchall()
        return [
            {
                "id": row["id"],
                "full_name": row["full_name"],
                "username": row["username"],
                "order_count": row["order_count"],
                "total_spent": row["total_spent"],
            }
            for row in rows
        ]

    async def get_user_rank(self, user_id: int) -> int | None:
        cursor = await self.conn.execute(
            """
            WITH ranked AS (
                SELECT
                    u.id,
                    ROW_NUMBER() OVER (
                        ORDER BY COUNT(o.id) DESC, COALESCE(SUM(o.price), 0) DESC
                    ) AS rank
                FROM users u
                INNER JOIN orders o ON o.user_id = u.id AND o.status = 'completed'
                GROUP BY u.id
            )
            SELECT rank FROM ranked WHERE id = ?
            """,
            (user_id,),
        )
        row = await cursor.fetchone()
        return row["rank"] if row else None

    async def export_settings_snapshot(self) -> str:
        services = await self.get_all_services()
        data: dict[str, object] = {
            "settings": {
                k: await self.get_setting(k)
                for k in DEFAULT_SETTINGS
            },
            "services": [],
        }
        for svc in services:
            tiers = await self.get_all_tiers_for_service(svc.id)
            data["services"].append(
                {
                    "slug": svc.slug,
                    "title": svc.title,
                    "emoji": svc.emoji,
                    "description": svc.description,
                    "min_quantity": svc.min_quantity,
                    "secret_day_bonus": svc.secret_day_bonus,
                    "is_active": svc.is_active,
                    "tiers": [
                        {
                            "quantity": t.quantity,
                            "price": t.price,
                            "label": t.label,
                            "is_active": t.is_active,
                        }
                        for t in tiers
                    ],
                }
            )
        return json.dumps(data, ensure_ascii=False, indent=2)
