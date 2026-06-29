from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from bot.database.db import Database
from bot.keyboards.inline import CB_MAIN, main_menu_reply_kb

router = Router()

# ── PREMIUM EMOJIS ────────────────────────────────────────────
E_HELLO    = "<tg-emoji emoji-id='5472055112702629499'>👋</tg-emoji>"
E_CAMERA   = "<tg-emoji emoji-id='5235837920081887219'>📸</tg-emoji>"
E_BOLT     = "<tg-emoji emoji-id='5431449001532594346'>⚡️</tg-emoji>"
E_USERS    = "<tg-emoji emoji-id='5372926953978341366'>👥</tg-emoji>"
E_HEART    = "<tg-emoji emoji-id='5449505950283078474'>❤️</tg-emoji>"
E_EYE      = "<tg-emoji emoji-id='5228686859663585439'>👁‍🗨</tg-emoji>"
E_CARD     = "<tg-emoji emoji-id='5422683699130933153'>🪪</tg-emoji>"
E_DOWN     = "<tg-emoji emoji-id='5470177992950946662'>👇</tg-emoji>"
E_CROSS    = "<tg-emoji emoji-id='5465665476971471368'>❌</tg-emoji>"
E_SPEAKER  = "<tg-emoji emoji-id='5438386937083763376'>📣</tg-emoji>"
E_CHECK    = "<tg-emoji emoji-id='5263001165867556824'>✅</tg-emoji>"
E_PLUS     = "<tg-emoji emoji-id='5438491618321665691'>➕</tg-emoji>"


# ── OBUNA TEKSHIRISH ──────────────────────────────────────────

async def check_sub(bot: Bot, user_id: int, channel: str) -> bool:
    """Foydalanuvchi kanalga obuna bo'lganmi?"""
    try:
        member = await bot.get_chat_member(channel, user_id)
        return member.status not in ("left", "kicked", "banned")
    except Exception:
        return False


async def get_sub_keyboard(channels: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for ch in channels:
        slug = ch.lstrip("@")
        rows.append([
            InlineKeyboardButton(
                text=f"➕ {ch}",
                url=f"https://t.me/{slug}"
            )
        ])
    rows.append([
        InlineKeyboardButton(text="✅ Obuna bo'ldim", callback_data="check_sub")
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ── ASOSIY MENYU ──────────────────────────────────────────────

async def send_main_menu(event: Message | CallbackQuery, db: Database) -> None:
    user = event.from_user
    db_user = await db.get_or_create_user(
        user.id, user.username, user.full_name or ""
    )
    name = user.full_name or "Do'st"

    text = (
        f"{E_HELLO} Salom, <b>{name}</b>!\n\n"
        f"{E_CAMERA} <b>Instagram SMM Bot</b>ga xush kelibsiz!\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_BOLT} Tez va xavfsiz xizmatlar:\n"
        f"   {E_USERS} Obunachi\n"
        f"   {E_HEART} Like\n"
        f"   {E_EYE} Prosmotr\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_CARD} Balansingiz: <b>{db_user.balance:,} so'm</b>\n\n"
        f"{E_DOWN} Kerakli bo'limni tanlang:"
    ).replace(",", " ")

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=main_menu_reply_kb())
        await event.answer()
    else:
        await event.answer(text, reply_markup=main_menu_reply_kb())


# ── /start ────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(
    message: Message,
    db: Database,
    admin_ids: tuple[int, ...],
    bot: Bot,
) -> None:
    required = await db.get_setting("required_channel")
    secret = await db.get_setting("secret_channel")

    # Obuna tekshiruv — required va secret kanallar
    channels_to_check = []
    if required:
        channels_to_check.append(required)
    if secret:
        channels_to_check.append(secret)

    unsubbed = []
    for ch in channels_to_check:
        if not await check_sub(bot, message.from_user.id, ch):
            unsubbed.append(ch)

    if unsubbed:
        kb = await get_sub_keyboard(unsubbed)
        channels_text = "\n".join(f"➕ <b>{ch}</b>" for ch in unsubbed)
        await message.answer(
            f"‼️ <b>Botdan foydalanish uchun, quyidagi kanallarga obuna bo'ling!</b>\n\n"
            f"{channels_text}",
            reply_markup=kb,
        )
        return

    await send_main_menu(message, db)


# ── OBUNANI TEKSHIRISH TUGMASI ────────────────────────────────

@router.callback_query(F.data == "check_sub")
async def cb_check_sub(
    callback: CallbackQuery,
    db: Database,
    bot: Bot,
    admin_ids: tuple[int, ...],
) -> None:
    required = await db.get_setting("required_channel")
    secret = await db.get_setting("secret_channel")

    channels_to_check = []
    if required:
        channels_to_check.append(required)
    if secret:
        channels_to_check.append(secret)

    unsubbed = []
    for ch in channels_to_check:
        if not await check_sub(bot, callback.from_user.id, ch):
            unsubbed.append(ch)

    if unsubbed:
        ch_list = ", ".join(unsubbed)
        await callback.answer(
            f"❌ Hali obuna bo'lmadingiz: {ch_list}",
            show_alert=True,
        )
        return

    await callback.answer("✅ Rahmat! Xush kelibsiz!")
    await callback.message.delete()
    await send_main_menu(callback, db)


# ── BOSH MENYU CALLBACK ───────────────────────────────────────

@router.callback_query(F.data == CB_MAIN)
async def cb_main(
    callback: CallbackQuery,
    db: Database,
    admin_ids: tuple[int, ...],
) -> None:
    await send_main_menu(callback, db)
