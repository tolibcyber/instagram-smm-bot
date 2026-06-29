from aiogram import Bot, Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.database.models import ORDER_STATUSES
from bot.keyboards.inline import (
    CB_ADMIN,
    CB_ADM_ADD_TIER,
    CB_ADM_BALANCE,
    CB_ADM_BONUS,
    CB_ADM_BROADCAST,
    CB_ADM_DONE,
    CB_ADM_ORDER,
    CB_ADM_ORDERS,
    CB_ADM_SERVICE,
    CB_ADM_SERVICES,
    CB_ADM_STATS,
    CB_ADM_STATUS,
    CB_ADM_TIER,
    CB_ADM_TIERS,
    CB_ADM_TOGGLE_SVC,
    CB_ADM_TOGGLE_TIER,
    CB_ADM_USERS,
    admin_menu_kb,
    admin_order_status_kb,
    admin_orders_kb,
    admin_service_kb,
    admin_services_kb,
    admin_tier_kb,
    admin_tiers_kb,
    back_to_main_kb,
)
from bot.states import AdminStates
from bot.utils.formatters import format_money, format_order_completed_user

router = Router()


def admin_filter(admin_ids: tuple[int, ...]):
    return lambda event: event.from_user.id in admin_ids


@router.message(Command("admin"))
async def cmd_admin(message: Message, admin_ids: tuple[int, ...]) -> None:
    if message.from_user.id not in admin_ids:
        return
    await message.answer(
        "⚙️ <b>Admin panel</b>\nKerakli bo'limni tanlang:",
        reply_markup=admin_menu_kb(),
    )


@router.callback_query(F.data == CB_ADMIN)
async def cb_admin_panel(callback: CallbackQuery, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        await callback.answer("Ruxsat yo'q!", show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        "⚙️ <b>Admin panel</b>\nKerakli bo'limni tanlang:",
        reply_markup=admin_menu_kb(),
    )


# ── Statistics ────────────────────────────────────────────────

@router.callback_query(F.data == CB_ADM_STATS)
async def cb_admin_stats(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await callback.answer()
    stats = await db.get_stats()
    secret_day = await db.get_secret_day_name()
    is_today = await db.is_secret_day()
    secret_line = f"🌟 Bugun maxsus kun!" if is_today else f"🔮 Maxsus kun: {secret_day} (sir)"

    text = (
        f"📊 <b>Statistika</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"👥 Foydalanuvchilar: <b>{stats['users']}</b>\n"
        f"📦 Jami buyurtmalar: <b>{stats['orders']}</b>\n"
        f"⏳ Kutilayotgan: <b>{stats['pending_orders']}</b>\n"
        f"💰 Jami daromad: <b>{format_money(stats['total_revenue'])}</b> so'm\n"
        f"📅 Bugungi daromad: <b>{format_money(stats['today_revenue'])}</b> so'm\n\n"
        f"{secret_line}"
    )
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)]
        ]
    )
    await callback.message.edit_text(text, reply_markup=kb)


# ── Services management ───────────────────────────────────────

@router.callback_query(F.data == CB_ADM_SERVICES)
async def cb_admin_services(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await callback.answer()
    services = await db.get_all_services()
    await callback.message.edit_text(
        "📋 <b>Xizmatlar boshqaruvi</b>\nTanlang:",
        reply_markup=admin_services_kb(services),
    )


@router.callback_query(F.data.startswith(f"{CB_ADM_SERVICE}:"))
async def cb_admin_service(
    callback: CallbackQuery, state: FSMContext, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return

    parts = callback.data.split(":")
    if len(parts) == 3 and parts[1].startswith("edit"):
        action = parts[1]
        service_id = int(parts[2])
        service = await db.get_service(service_id)
        if not service:
            return

        state_map = {
            "edit_title": (AdminStates.edit_service_title, "Yangi nom yuboring:"),
            "edit_desc": (AdminStates.edit_service_description, "Yangi tavsif yuboring:"),
            "edit_min": (AdminStates.edit_service_min_qty, "Minimal miqdor (raqam):"),
            "edit_bonus": (AdminStates.edit_service_bonus, "Maxsus kun bonusi (raqam):"),
        }
        if action in state_map:
            st, prompt = state_map[action]
            await state.set_state(st)
            await state.update_data(service_id=service_id, edit_field=action)
            await callback.answer()
            await callback.message.edit_text(
                f"✏️ {service.emoji} <b>{service.title}</b>\n{prompt}"
            )
        return

    service_id = int(parts[1])
    service = await db.get_service(service_id)
    if not service:
        await callback.answer("Topilmadi", show_alert=True)
        return

    await callback.answer()
    status = "✅ Faol" if service.is_active else "❌ O'chirilgan"
    text = (
        f"{service.emoji} <b>{service.title}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📝 {service.description}\n"
        f"📉 Min: {format_money(service.min_quantity)} ta\n"
        f"🎁 Maxsus bonus: +{format_money(service.secret_day_bonus)} ta\n"
        f"📌 Holat: {status}"
    )
    await callback.message.edit_text(
        text, reply_markup=admin_service_kb(service_id, service.is_active)
    )


@router.message(AdminStates.edit_service_title)
async def admin_edit_title(message: Message, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    await db.update_service(data["service_id"], title=message.text.strip())
    await state.clear()
    await message.answer("✅ Nom yangilandi!")


@router.message(AdminStates.edit_service_description)
async def admin_edit_desc(message: Message, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    await db.update_service(data["service_id"], description=message.text.strip())
    await state.clear()
    await message.answer("✅ Tavsif yangilandi!")


@router.message(AdminStates.edit_service_min_qty)
async def admin_edit_min(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam kiriting:")
        return
    data = await state.get_data()
    await db.update_service(data["service_id"], min_quantity=int(message.text.strip()))
    await state.clear()
    await message.answer("✅ Minimal miqdor yangilandi!")


@router.message(AdminStates.edit_service_bonus)
async def admin_edit_bonus(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam kiriting:")
        return
    data = await state.get_data()
    await db.update_service(
        data["service_id"], secret_day_bonus=int(message.text.strip())
    )
    await state.clear()
    await message.answer("✅ Maxsus kun bonusi yangilandi!")


@router.callback_query(F.data.startswith(f"{CB_ADM_TOGGLE_SVC}:"))
async def cb_toggle_service(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    service_id = int(callback.data.split(":")[1])
    service = await db.get_service(service_id)
    if not service:
        return
    await db.update_service(service_id, is_active=not service.is_active)
    await callback.answer("✅ Yangilandi!")
    service = await db.get_service(service_id)
    status = "✅ Faol" if service.is_active else "❌ O'chirilgan"
    text = (
        f"{service.emoji} <b>{service.title}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📝 {service.description}\n"
        f"📉 Min: {format_money(service.min_quantity)} ta\n"
        f"🎁 Maxsus bonus: +{format_money(service.secret_day_bonus)} ta\n"
        f"📌 Holat: {status}"
    )
    await callback.message.edit_text(
        text, reply_markup=admin_service_kb(service_id, service.is_active)
    )


# ── Price tiers ───────────────────────────────────────────────

@router.callback_query(F.data.startswith(f"{CB_ADM_TIERS}:"))
async def cb_admin_tiers(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    service_id = int(callback.data.split(":")[1])
    service = await db.get_service(service_id)
    tiers = await db.get_all_tiers_for_service(service_id)
    await callback.answer()
    await callback.message.edit_text(
        f"💰 <b>{service.title if service else 'Xizmat'} — Narxlar</b>",
        reply_markup=admin_tiers_kb(service_id, tiers),
    )


@router.callback_query(F.data.startswith(f"{CB_ADM_TIER}:"))
async def cb_admin_tier(
    callback: CallbackQuery, state: FSMContext, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return

    parts = callback.data.split(":")
    if len(parts) == 3:
        action, tier_id = parts[1], int(parts[2])
        tier = await db.get_tier(tier_id)
        if not tier:
            return

        prompts = {
            "qty": (AdminStates.edit_tier_quantity, "Yangi miqdor (raqam):"),
            "price": (AdminStates.edit_tier_price, "Yangi narx so'mda (raqam):"),
            "label": (AdminStates.edit_tier_label, "Yangi label:"),
        }
        if action in prompts:
            st, prompt = prompts[action]
            await state.set_state(st)
            await state.update_data(tier_id=tier_id, service_id=tier.service_id)
            await callback.answer()
            await callback.message.edit_text(
                f"✏️ <b>{tier.label}</b>\n{prompt}"
            )
        return

    tier_id = int(parts[1])
    tier = await db.get_tier(tier_id)
    if not tier:
        return
    await callback.answer()
    status = "✅ Faol" if tier.is_active else "❌ O'chirilgan"
    text = (
        f"💰 <b>{tier.label}</b>\n"
        f"📦 Miqdor: {format_money(tier.quantity)} ta\n"
        f"💵 Narx: {format_money(tier.price)} so'm\n"
        f"📌 {status}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=admin_tier_kb(tier_id, tier.service_id, tier.is_active),
    )


@router.message(AdminStates.edit_tier_quantity)
async def admin_edit_tier_qty(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    data = await state.get_data()
    await db.update_tier(data["tier_id"], quantity=int(message.text.strip()))
    await state.clear()
    await message.answer("✅ Miqdor yangilandi!")


@router.message(AdminStates.edit_tier_price)
async def admin_edit_tier_price(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    data = await state.get_data()
    await db.update_tier(data["tier_id"], price=int(message.text.strip()))
    await state.clear()
    await message.answer("✅ Narx yangilandi!")


@router.message(AdminStates.edit_tier_label)
async def admin_edit_tier_label(message: Message, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    await db.update_tier(data["tier_id"], label=message.text.strip())
    await state.clear()
    await message.answer("✅ Label yangilandi!")


@router.callback_query(F.data.startswith(f"{CB_ADM_TOGGLE_TIER}:"))
async def cb_toggle_tier(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    tier_id = int(callback.data.split(":")[1])
    tier = await db.get_tier(tier_id)
    if not tier:
        return
    await db.update_tier(tier_id, is_active=not tier.is_active)
    await callback.answer("✅ Yangilandi!")
    tier = await db.get_tier(tier_id)
    status = "✅ Faol" if tier.is_active else "❌ O'chirilgan"
    text = (
        f"💰 <b>{tier.label}</b>\n"
        f"📦 Miqdor: {format_money(tier.quantity)} ta\n"
        f"💵 Narx: {format_money(tier.price)} so'm\n"
        f"📌 {status}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=admin_tier_kb(tier_id, tier.service_id, tier.is_active),
    )


@router.callback_query(F.data.startswith(f"{CB_ADM_ADD_TIER}:"))
async def cb_add_tier(callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    service_id = int(callback.data.split(":")[1])
    await state.set_state(AdminStates.add_tier_quantity)
    await state.update_data(service_id=service_id)
    await callback.answer()
    await callback.message.edit_text("➕ Yangi narx — miqdorni kiriting (raqam):")


@router.message(AdminStates.add_tier_quantity)
async def admin_add_tier_qty(message: Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    await state.update_data(new_qty=int(message.text.strip()))
    await state.set_state(AdminStates.add_tier_price)
    await message.answer("💰 Narxni so'mda kiriting:")


@router.message(AdminStates.add_tier_price)
async def admin_add_tier_price(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    data = await state.get_data()
    qty = data["new_qty"]
    price = int(message.text.strip())
    label = f"{qty:,} ta".replace(",", " ")
    await db.add_tier(data["service_id"], qty, price, label)
    await state.clear()
    await message.answer(f"✅ Yangi narx qo'shildi: {label} — {format_money(price)} so'm")


# ── Bonus settings ────────────────────────────────────────────

@router.callback_query(F.data == CB_ADM_BONUS)
async def cb_admin_bonus(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await callback.answer()
    daily = await db.get_daily_bonus_amount()
    secret_day = await db.get_secret_day_name()
    is_today = await db.is_secret_day()

    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✏️ Kunlik bonus miqdori",
                    callback_data="adm_edit_daily",
                )
            ],
            [InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)],
        ]
    )

    today_line = "🌟 BUGUN maxsus kun!" if is_today else f"🔮 Bu hafta: {secret_day}"
    await callback.message.edit_text(
        f"🎁 <b>Bonus sozlamalari</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📅 Kunlik bonus: <b>{format_money(daily)}</b> so'm\n"
        f"{today_line}\n\n"
        f"<i>Maxsus kun har hafta avtomatik random tanlanadi.</i>",
        reply_markup=kb,
    )


@router.callback_query(F.data == "adm_edit_daily")
async def cb_edit_daily_bonus(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await state.set_state(AdminStates.edit_daily_bonus)
    await callback.answer()
    await callback.message.edit_text("Yangi kunlik bonus miqdorini kiriting (so'm):")


@router.message(AdminStates.edit_daily_bonus)
async def admin_edit_daily_bonus(message: Message, state: FSMContext, db: Database) -> None:
    if not message.text or not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    await db.set_setting("daily_bonus_amount", message.text.strip())
    await state.clear()
    await message.answer("✅ Kunlik bonus yangilandi!")


# ── Orders management ─────────────────────────────────────────

@router.callback_query(F.data == CB_ADM_ORDERS)
async def cb_admin_orders(callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await callback.answer()
    orders = await db.get_pending_orders(limit=20)
    if not orders:
        await callback.message.edit_text(
            "📦 Kutilayotgan buyurtmalar yo'q.",
            reply_markup=admin_orders_kb([]),
        )
        return
    await callback.message.edit_text(
        "📦 <b>Kutilayotgan buyurtmalar</b>",
        reply_markup=admin_orders_kb(orders),
    )


@router.callback_query(F.data.startswith(f"{CB_ADM_ORDER}:"))
async def cb_admin_order_detail(
    callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    order_id = int(callback.data.split(":")[1])
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Topilmadi", show_alert=True)
        return

    service = await db.get_service(order.service_id)
    user = await db.get_user(order.user_id)
    status = ORDER_STATUSES.get(order.status, order.status)
    bonus = f"\n🎁 Bonus: +{order.bonus_quantity}" if order.bonus_quantity else ""

    await callback.answer()
    text = (
        f"📦 <b>Buyurtma #{order.id}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"👤 {user.full_name if user else '?'} (<code>{order.user_id}</code>)\n"
        f"{service.emoji if service else ''} {service.title if service else '?'}: "
        f"{format_money(order.quantity)} ta{bonus}\n"
        f"🔗 {order.instagram_target}\n"
        f"💰 {format_money(order.price)} so'm\n"
        f"📌 {status}"
    )
    await callback.message.edit_text(
        text, reply_markup=admin_order_status_kb(order_id, order.status)
    )


async def _complete_order(
    order_id: int,
    db: Database,
    bot: Bot,
    admin_message: Message | None = None,
) -> bool:
    order = await db.get_order(order_id)
    if not order:
        return False

    if order.status == "completed":
        return False

    if order.status == "cancelled":
        return False

    await db.update_order_status(order_id, "completed")

    service = await db.get_service(order.service_id)
    user_text = format_order_completed_user(
        order_id=order_id,
        service_title=service.title if service else "Xizmat",
        service_emoji=service.emoji if service else "📦",
        quantity=order.quantity,
        bonus=order.bonus_quantity,
        target=order.instagram_target,
    )

    try:
        await bot.send_message(order.user_id, user_text)
    except Exception:
        pass

    if admin_message:
        done_text = (
            f"✅ <b>BAJARILDI — #{order_id}</b>\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Mijozga xabar yuborildi.\n"
            f"🔗 {order.instagram_target}"
        )
        try:
            await admin_message.edit_text(done_text)
        except Exception:
            pass

    return True


@router.callback_query(F.data.startswith(f"{CB_ADM_DONE}:"))
async def cb_admin_complete_order(
    callback: CallbackQuery, db: Database, bot: Bot, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        await callback.answer("Ruxsat yo'q!", show_alert=True)
        return

    order_id = int(callback.data.split(":")[1])
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi", show_alert=True)
        return

    if order.status == "completed":
        await callback.answer("Allaqachon bajarilgan ✅", show_alert=True)
        return

    ok = await _complete_order(
        order_id, db, bot, admin_message=callback.message
    )
    if ok:
        await callback.answer("✅ Buyurtma bajarildi! Mijozga xabar ketdi.", show_alert=True)
    else:
        await callback.answer("Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data.startswith(f"{CB_ADM_STATUS}:"))
async def cb_admin_order_status(
    callback: CallbackQuery, db: Database, bot: Bot, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    parts = callback.data.split(":")
    status, order_id = parts[1], int(parts[2])
    order = await db.get_order(order_id)
    if not order:
        return

    if status == "completed":
        ok = await _complete_order(
            order_id, db, bot, admin_message=callback.message
        )
        if ok:
            await callback.answer("✅ Bajarildi! Mijozga xabar ketdi.", show_alert=True)
        return

    await db.update_order_status(order_id, status)
    await callback.answer(f"✅ Holat: {ORDER_STATUSES.get(status, status)}")

    if status == "processing":
        try:
            await bot.send_message(
                order.user_id,
                f"🔄 <b>Buyurtma #{order_id}</b>\n\n"
                f"Admin buyurtmangizni ko'rib chiqmoqda.\n"
                f"Tez orada bajariladi! ⏳",
            )
        except Exception:
            pass

    if status == "cancelled":
        refunded = await db.add_balance(
            order.user_id, order.price, f"Buyurtma #{order_id} bekor qilindi"
        )
        try:
            await bot.send_message(
                order.user_id,
                f"❌ <b>Buyurtma #{order_id} bekor qilindi</b>\n\n"
                f"💰 {format_money(order.price)} so'm balansingizga qaytarildi.\n"
                f"Joriy balans: <b>{format_money(refunded)}</b> so'm",
            )
        except Exception:
            pass

        done_text = (
            f"❌ <b>BEKOR QILINDI — #{order_id}</b>\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Pul mijozga qaytarildi."
        )
        try:
            await callback.message.edit_text(done_text)
        except Exception:
            pass
        return

    await callback.message.edit_text(
        f"📦 Buyurtma #{order_id} — {ORDER_STATUSES.get(status, status)}",
        reply_markup=admin_order_status_kb(order_id, status),
    )


# ── User balance management ───────────────────────────────────

@router.callback_query(F.data == CB_ADM_USERS)
async def cb_admin_users(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await state.set_state(AdminStates.search_user)
    await callback.answer()
    await callback.message.edit_text(
        "👥 Foydalanuvchi qidirish:\n"
        "ID yoki username yuboring:"
    )


@router.message(AdminStates.search_user)
async def admin_search_user(message: Message, state: FSMContext, db: Database) -> None:
    query = message.text.strip() if message.text else ""
    users = await db.search_users(query)
    if not users:
        await message.answer("Topilmadi. Qayta urinib ko'ring:")
        return

    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    rows = []
    for u in users[:10]:
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{u.full_name} — {format_money(u.balance)} so'm",
                    callback_data=f"{CB_ADM_BALANCE}:{u.id}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)])
    await state.clear()
    await message.answer(
        "👥 Natijalar:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )


@router.callback_query(F.data.startswith(f"{CB_ADM_BALANCE}:"))
async def cb_admin_balance(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    user_id = int(callback.data.split(":")[1])
    await state.set_state(AdminStates.add_user_balance)
    await state.update_data(target_user_id=user_id)
    await callback.answer()
    await callback.message.edit_text(
        f"💳 Foydalanuvchi <code>{user_id}</code>\n"
        f"Qo'shiladigan summani kiriting (manfiy — ayirish):"
    )


@router.message(AdminStates.add_user_balance)
async def admin_add_balance(message: Message, state: FSMContext, db: Database) -> None:
    text = message.text.strip() if message.text else ""
    if not text.lstrip("-").isdigit():
        await message.answer("⚠️ Faqat raqam:")
        return
    data = await state.get_data()
    amount = int(text)
    new_balance = await db.add_balance(
        data["target_user_id"], amount, "Admin tomonidan"
    )
    await state.clear()
    await message.answer(
        f"✅ Balans yangilandi!\nYangi balans: {format_money(new_balance)} so'm"
    )


# ── Broadcast ─────────────────────────────────────────────────

@router.callback_query(F.data == CB_ADM_BROADCAST)
async def cb_broadcast(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await state.set_state(AdminStates.broadcast_message)
    await callback.answer()
    await callback.message.edit_text(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yuboring:"
    )


@router.message(AdminStates.broadcast_message)
async def admin_broadcast(
    message: Message, state: FSMContext, db: Database, bot: Bot
) -> None:
    await state.clear()
    cursor = await db.conn.execute("SELECT id FROM users")
    rows = await cursor.fetchall()
    sent, failed = 0, 0
    for row in rows:
        try:
            await bot.copy_message(row["id"], message.chat.id, message.message_id)
            sent += 1
        except Exception:
            failed += 1
    await message.answer(f"📢 Yuborildi: {sent}, Xato: {failed}")


# ── KANAL BOSHQARUVI ──────────────────────────────────────────

from bot.keyboards.inline import (
    CB_ADM_CHANNELS, CB_ADM_SET_REQ, CB_ADM_SET_SEC,
    CB_ADM_DEL_REQ, CB_ADM_DEL_SEC, admin_channels_kb,
)
from aiogram.fsm.state import State, StatesGroup as _SG

class ChannelStates(_SG):
    set_required = State()
    set_secret   = State()


@router.callback_query(F.data == CB_ADM_CHANNELS)
async def cb_admin_channels(
    callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await callback.answer()
    required = await db.get_setting("required_channel")
    secret   = await db.get_setting("secret_channel")
    text = (
        "📡 <b>Kanal boshqaruvi</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔒 <b>Majburiy obuna:</b> {required or 'Qo\'yilmagan'}\n"
        f"   └ /start bosganda tekshiriladi\n\n"
        f"🌟 <b>Maxfiy kanal:</b> {secret or 'Qo\'yilmagan'}\n"
        f"   └ A'zolarga VIP xabar chiqadi\n\n"
        f"Quyidan o'zgartiring:"
    )
    await callback.message.edit_text(
        text, reply_markup=admin_channels_kb(required, secret)
    )


@router.callback_query(F.data == CB_ADM_SET_REQ)
async def cb_set_required(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await state.set_state(ChannelStates.set_required)
    await callback.answer()
    await callback.message.edit_text(
        "📢 <b>Majburiy kanal</b>\n\n"
        "Kanal username'ini yuboring:\n"
        "Masalan: <code>@TolibTokyo</code>"
    )


@router.callback_query(F.data == CB_ADM_SET_SEC)
async def cb_set_secret(
    callback: CallbackQuery, state: FSMContext, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await state.set_state(ChannelStates.set_secret)
    await callback.answer()
    await callback.message.edit_text(
        "🌟 <b>Maxfiy kanal</b>\n\n"
        "Kanal username'ini yuboring:\n"
        "Masalan: <code>@MyVIPChannel</code>\n\n"
        "<i>Bu kanal a'zolariga /start bosganda maxsus VIP xabar chiqadi.</i>"
    )


@router.message(ChannelStates.set_required)
async def admin_save_required(
    message: Message, state: FSMContext, db: Database
) -> None:
    channel = message.text.strip() if message.text else ""
    if not channel.startswith("@"):
        await message.answer("⚠️ @ bilan boshlang! Masalan: <code>@TolibTokyo</code>")
        return
    await db.set_setting("required_channel", channel)
    await state.clear()
    await message.answer(
        f"✅ Majburiy kanal saqlandi: <b>{channel}</b>\n\n"
        f"Endi /start bosganda barcha foydalanuvchilar shu kanalga obuna bo'lishi kerak."
    )


@router.message(ChannelStates.set_secret)
async def admin_save_secret(
    message: Message, state: FSMContext, db: Database
) -> None:
    channel = message.text.strip() if message.text else ""
    if not channel.startswith("@"):
        await message.answer("⚠️ @ bilan boshlang! Masalan: <code>@MyVIPChannel</code>")
        return
    await db.set_setting("secret_channel", channel)
    await state.clear()
    await message.answer(
        f"✅ Maxfiy kanal saqlandi: <b>{channel}</b>\n\n"
        f"Bu kanal a'zolari /start bosganda VIP xabar ko'radi."
    )


@router.callback_query(F.data == CB_ADM_DEL_REQ)
async def cb_del_required(
    callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await db.set_setting("required_channel", "")
    await callback.answer("Majburiy kanal ochirildi!", show_alert=True)
    secret = await db.get_setting("secret_channel")
    text = "Kanal boshqaruvi\n\nMajburiy obuna: Ochirildi\nEndi bot hamma uchun ochiq."
    await callback.message.edit_text(text, reply_markup=admin_channels_kb("", secret))


@router.callback_query(F.data == CB_ADM_DEL_SEC)
async def cb_del_secret(
    callback: CallbackQuery, db: Database, admin_ids: tuple[int, ...]
) -> None:
    if callback.from_user.id not in admin_ids:
        return
    await db.set_setting("secret_channel", "")
    await callback.answer("Maxfiy kanal ochirildi!", show_alert=True)
    required = await db.get_setting("required_channel")
    req_label = required if required else "Qoyilmagan"
    text = f"Kanal boshqaruvi\n\nMajburiy obuna: {req_label}\nMaxfiy kanal: Ochirildi"
    await callback.message.edit_text(text, reply_markup=admin_channels_kb(required, ""))
