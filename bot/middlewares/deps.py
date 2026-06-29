from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from typing import Any, Awaitable, Callable

from bot.database.db import Database


class DatabaseMiddleware(BaseMiddleware):
    def __init__(self, db: Database) -> None:
        self.db = db

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["db"] = self.db
        return await handler(event, data)


class ConfigMiddleware(BaseMiddleware):
    def __init__(
        self,
        admin_ids: tuple[int, ...],
        payment_channel: str | None,
    ) -> None:
        self.admin_ids = admin_ids
        self.payment_channel = payment_channel

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["admin_ids"] = self.admin_ids
        data["payment_channel"] = self.payment_channel
        return await handler(event, data)


class SubscriptionMiddleware(BaseMiddleware):
    def __init__(self, db: Database) -> None:
        self.db = db

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        from aiogram.filters import CommandStart
        from aiogram import Bot

        # Foydalanuvchi va botni aniqlaymiz
        if isinstance(event, Message):
            user_id = event.from_user.id
            # /start buyrug'ini o'tkazib yuboramiz
            if event.text and event.text.startswith("/start"):
                return await handler(event, data)
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            # check_sub callback ni o'tkazib yuboramiz
            if event.data == "check_sub":
                return await handler(event, data)
        else:
            return await handler(event, data)

        bot: Bot = data["bot"]
        required = await self.db.get_setting("required_channel")
        secret = await self.db.get_setting("secret_channel")

        channels = []
        if required:
            channels.append(required)
        if secret:
            channels.append(secret)

        if not channels:
            return await handler(event, data)

        # Kanallarni tekshiramiz
        for ch in channels:
            try:
                member = await bot.get_chat_member(ch, user_id)
                if member.status in ("left", "kicked", "banned"):
                    # A'zo emas — xabar yuboramiz
                    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
                    rows = []
                    for c in channels:
                        slug = c.lstrip("@")
                        rows.append([InlineKeyboardButton(
                            text=f"➕ {c}",
                            url=f"https://t.me/{slug}"
                        )])
                    rows.append([InlineKeyboardButton(
                        text="✅ Obuna bo'ldim",
                        callback_data="check_sub"
                    )])
                    kb = InlineKeyboardMarkup(inline_keyboard=rows)

                    ch_text = "\n".join(f"➕ <b>{c}</b>" for c in channels)
                    text = (
                        f"‼️ <b>Botdan foydalanish uchun, quyidagi kanallarga obuna bo'ling!</b>\n\n"
                        f"{ch_text}"
                    )

                    if isinstance(event, Message):
                        await event.answer(text, reply_markup=kb)
                    elif isinstance(event, CallbackQuery):
                        await event.answer("❌ Avval kanalga obuna bo'ling!", show_alert=True)
                        await event.message.answer(text, reply_markup=kb)
                    return  # handleni chaqirmaymiz
            except Exception:
                pass

        return await handler(event, data)