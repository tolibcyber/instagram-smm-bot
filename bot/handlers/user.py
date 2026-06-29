from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.database.models import ORDER_STATUSES
from bot.keyboards.inline import (
    CB_BONUS,
    CB_HELP,
    CB_INSTAGRAM,
    CB_ORDERS,
    CB_PROFILE,
    CB_TOP,
    back_to_main_kb,
    instagram_services_kb,
)
from bot.utils.formatters import format_money, format_top_users, E

router = Router()


# ── REPLY TUGMALAR ────────────────────────────────────────────

@router.message(F.text == "📸 Instagram xizmatlari")
async def msg_instagram(message: Message, db: Database) -> None:
    await _show_instagram(message, db)

@router.message(F.text == "👤 Profil")
async def msg_profile(message: Message, db: Database) -> None:
    await _show_profile(message, db)

@router.message(F.text == "📦 Buyurtmalarim")
async def msg_orders(message: Message, db: Database) -> None:
    await _show_orders(message, db)

@router.message(F.text == "🏆 Top")
async def msg_top(message: Message, db: Database) -> None:
    await _show_top(message, db)

@router.message(F.text == "❓ Yordam")
async def msg_help(message: Message) -> None:
    await _show_help(message)

@router.message(F.text == "🎁 Bonus")
async def msg_bonus(message: Message, db: Database) -> None:
    await _show_bonus(message, db)


# ── INLINE CALLBACKS ──────────────────────────────────────────

@router.callback_query(F.data == CB_INSTAGRAM)
async def cb_instagram(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    await _show_instagram(callback.message, db, edit=True)

@router.callback_query(F.data == CB_PROFILE)
async def cb_profile(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    await _show_profile(callback.message, db, edit=True)

@router.callback_query(F.data == CB_ORDERS)
async def cb_orders(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    await _show_orders(callback.message, db, edit=True)

@router.callback_query(F.data == CB_TOP)
async def cb_top(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    await _show_top(callback.message, db, edit=True)

@router.callback_query(F.data == CB_HELP)
async def cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    await _show_help(callback.message, edit=True)

@router.callback_query(F.data == CB_BONUS)
async def cb_bonus(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    await _show_bonus(callback.message, db, edit=True)


# ── ICHKI FUNKSIYALAR ─────────────────────────────────────────

async def _show_instagram(target, db: Database, edit: bool = False) -> None:
    services = await db.get_active_services()
    if not services:
        text = f"{E['warn']} Hozircha xizmatlar mavjud emas."
        kb = back_to_main_kb()
    else:
        text = (
            f"{E['camera']} <b>Instagram xizmatlari</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Quyidagi bo'limlardan birini tanlang:"
        )
        kb = instagram_services_kb(services)

    if edit:
        await target.edit_text(text, reply_markup=kb)
    else:
        await target.answer(text, reply_markup=kb)


async def _show_profile(target, db: Database, edit: bool = False) -> None:
    user_id = target.chat.id if hasattr(target, 'chat') else target.from_user.id
    user = await db.get_user(user_id)
    if not user:
        return

    username = f"@{user.username}" if user.username else "—"
    text = (
        f"{E['user']} <b>Profil</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{E['id']} ID: <code>{user.id}</code>\n"
        f"{E['badge']} Username: {username}\n"
        f"{E['card']} Balans: <b>{format_money(user.balance)} so'm</b>\n"
        f"{E['calendar']} Ro'yxatdan o'tgan: {user.created_at.strftime('%d.%m.%Y')}"
    )
    if edit:
        await target.edit_text(text, reply_markup=back_to_main_kb())
    else:
        await target.answer(text, reply_markup=back_to_main_kb())


async def _show_orders(target, db: Database, edit: bool = False) -> None:
    user_id = target.chat.id if hasattr(target, 'chat') else target.from_user.id
    orders = await db.get_user_orders(user_id, limit=10)

    if not orders:
        text = f"{E['box']} Sizda hali buyurtmalar yo'q."
        if edit:
            await target.edit_text(text, reply_markup=back_to_main_kb())
        else:
            await target.answer(text, reply_markup=back_to_main_kb())
        return

    lines = [f"{E['box']} <b>Buyurtmalarim</b>", "━━━━━━━━━━━━━━━━━━━━"]
    for order in orders:
        service = await db.get_service(order.service_id)
        svc_name = service.title if service else "?"
        status = ORDER_STATUSES.get(order.status, order.status)
        bonus = f" +{order.bonus_quantity} bonus" if order.bonus_quantity else ""
        lines.append(
            f"\n<b>#{order.id}</b> {svc_name}\n"
            f"{E['chart']} {format_money(order.quantity)}{bonus} ta\n"
            f"{E['money']} {format_money(order.price)} so'm\n"
            f"{E['link']} {order.instagram_target}\n"
            f"{status}"
        )

    text = "\n".join(lines)
    if edit:
        await target.edit_text(text, reply_markup=back_to_main_kb())
    else:
        await target.answer(text, reply_markup=back_to_main_kb())


async def _show_top(target, db: Database, edit: bool = False) -> None:
    top = await db.get_top_users(limit=10)
    user_id = target.chat.id if hasattr(target, 'chat') else target.from_user.id
    text = format_top_users(top, current_user_id=user_id)
    if edit:
        await target.edit_text(text, reply_markup=back_to_main_kb())
    else:
        await target.answer(text, reply_markup=back_to_main_kb())


async def _show_help(target, edit: bool = False) -> None:
    text = (
        f"{E['help']} <b>Yordam</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>Qanday buyurtma berish?</b>\n"
        f"{E['one']} Instagram bo'limini tanlang\n"
        f"{E['two']} Obunachi / Like / Prosmotr tanlang\n"
        f"{E['three']} Kerakli miqdorni tanlang\n"
        f"{E['four']} Instagram havola yoki username kiriting\n"
        f"{E['five']} Tasdiqlang\n\n"
        f"<b>Bonus tizimi:</b>\n"
        f"{E['gift']} Har kuni bonus oling\n"
        f"{E['star']} Haftada 1 maxsus kun — har buyurtmaga bonus!\n\n"
        f"<b>Muammo bo'lsa:</b>\n"
        f"{E['dev']} @TolibDev ga yozing"
    )
    if edit:
        await target.edit_text(text, reply_markup=back_to_main_kb())
    else:
        await target.answer(text, reply_markup=back_to_main_kb())


async def _show_bonus(target, db: Database, edit: bool = False) -> None:
    daily = await db.get_daily_bonus_amount()
    is_today = await db.is_secret_day()
    bonus_line = (
        f"{E['star']} Bugun maxsus kun! Bonus 2x!"
        if is_today else
        f"{E['calendar']} Kunlik bonus: <b>{format_money(daily)} so'm</b>"
    )

    text = (
        f"{E['gift']} <b>Bonus tizimi</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{bonus_line}\n\n"
        f"💡 Har kuni /bonus buyrug'i orqali bonus oling!\n"
        f"{E['star']} Haftada 1 ta maxsus kun bo'ladi — o'sha kuni\n"
        f"har bir buyurtmaga qo'shimcha bonus beriladi."
    )
    if edit:
        await target.edit_text(text, reply_markup=back_to_main_kb())
    else:
        await target.answer(text, reply_markup=back_to_main_kb())
