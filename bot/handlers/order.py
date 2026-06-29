import re

from aiogram import Bot, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.keyboards.inline import (
    CB_CANCEL,
    CB_CONFIRM,
    CB_SERVICE,
    CB_TIER,
    back_to_main_kb,
    cancel_kb,
    confirm_order_kb,
    price_tiers_kb,
)
from bot.states import OrderStates
from bot.utils.formatters import (
    format_admin_new_order,
    format_money,
    format_order_accepted_user,
    format_order_summary,
    format_service_header,
    format_tier_line,
)

router = Router()

INSTAGRAM_PATTERN = re.compile(
    r"^(?:https?://)?(?:www\.)?instagram\.com/[\w.\-/]+|@[\w.]+|[\w.]+$",
    re.IGNORECASE,
)


@router.callback_query(F.data.startswith(f"{CB_SERVICE}:"))
async def cb_select_service(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    service_id = int(callback.data.split(":")[1])
    service = await db.get_service(service_id)
    if not service or not service.is_active:
        await callback.message.edit_text(
            "⚠️ Xizmat topilmadi yoki o'chirilgan.",
            reply_markup=back_to_main_kb(),
        )
        return

    tiers = await db.get_tiers_for_service(service_id)
    if not tiers:
        await callback.message.edit_text(
            "⚠️ Bu xizmat uchun narxlar hali qo'shilmagan.",
            reply_markup=back_to_main_kb(),
        )
        return

    lines = [
        format_service_header(service.title, service.emoji, service.description),
        f"📊 Minimal buyurtma: <b>{format_money(service.min_quantity)}</b> ta\n",
        "<b>💰 Narxlar:</b>",
    ]
    for tier in tiers:
        lines.append(format_tier_line(tier.quantity, tier.price, tier.label))

    lines.append("\n👇 Kerakli miqdorni tanlang:")
    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=price_tiers_kb(service_id, tiers),
    )


@router.callback_query(F.data.startswith(f"{CB_TIER}:"))
async def cb_select_tier(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    await callback.answer()
    tier_id = int(callback.data.split(":")[1])
    tier = await db.get_tier(tier_id)
    if not tier or not tier.is_active:
        await callback.message.edit_text(
            "⚠️ Narx topilmadi.",
            reply_markup=back_to_main_kb(),
        )
        return

    service = await db.get_service(tier.service_id)
    if not service:
        return

    await state.update_data(
        tier_id=tier.id,
        service_id=service.id,
        quantity=tier.quantity,
        price=tier.price,
    )
    await state.set_state(OrderStates.waiting_instagram)

    target_hint = {
        "obunachi": "Instagram username (@username yoki havola)",
        "like": "Post havolasi",
        "prosmotr": "Reels/Video havolasi",
    }.get(service.slug, "Instagram havola yoki username")

    text = (
        f"{service.emoji} <b>{service.title}</b> — {tier.label}\n"
        f"💰 Narxi: <b>{format_money(tier.price)}</b> so'm\n\n"
        f"🔗 {target_hint} yuboring:"
    )
    await callback.message.edit_text(text, reply_markup=cancel_kb())


@router.message(OrderStates.waiting_instagram)
async def process_instagram_link(
    message: Message, state: FSMContext, db: Database
) -> None:
    target = message.text.strip() if message.text else ""
    if not INSTAGRAM_PATTERN.match(target):
        await message.answer(
            "⚠️ Noto'g'ri format. Qayta kiriting:\n"
            "Misol: <code>@username</code> yoki "
            "<code>https://instagram.com/p/...</code>",
            reply_markup=cancel_kb(),
        )
        return

    data = await state.get_data()
    service = await db.get_service(data["service_id"])
    user = await db.get_user(message.from_user.id)
    if not service or not user:
        await state.clear()
        return

    bonus = 0
    if await db.is_secret_day():
        bonus = service.secret_day_bonus

    await state.update_data(instagram_target=target, bonus_quantity=bonus)
    await state.set_state(OrderStates.confirm_order)

    text = format_order_summary(
        service.title,
        service.emoji,
        data["quantity"],
        data["price"],
        bonus,
        target,
        user.balance,
    )
    await message.answer(text, reply_markup=confirm_order_kb())


@router.callback_query(F.data == CB_CONFIRM, OrderStates.confirm_order)
async def cb_confirm_order(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    bot: Bot,
    admin_ids: tuple[int, ...],
) -> None:
    data = await state.get_data()
    user = await db.get_user(callback.from_user.id)
    service = await db.get_service(data["service_id"])
    tier = await db.get_tier(data["tier_id"])

    if not user or not service or not tier:
        await state.clear()
        await callback.answer("Xatolik yuz berdi", show_alert=True)
        return

    price = data["price"]
    if user.balance < price:
        await callback.answer(
            f"Balans yetarli emas! Yetishmaydi: {format_money(price - user.balance)} so'm",
            show_alert=True,
        )
        return

    success = await db.deduct_balance(
        callback.from_user.id, price, f"Buyurtma #{service.title}"
    )
    if not success:
        await callback.answer("Balans yetarli emas!", show_alert=True)
        return

    bonus = data.get("bonus_quantity", 0)
    order_id = await db.create_order(
        user_id=callback.from_user.id,
        service_id=service.id,
        tier_id=tier.id,
        quantity=data["quantity"],
        price=price,
        bonus_quantity=bonus,
        instagram_target=data["instagram_target"],
    )

    await state.clear()
    await callback.answer("✅ Buyurtma qabul qilindi!", show_alert=True)

    text = format_order_accepted_user(
        order_id=order_id,
        service_title=service.title,
        service_emoji=service.emoji,
        quantity=data["quantity"],
        price=price,
        bonus=bonus,
        target=data["instagram_target"],
    )
    await callback.message.edit_text(text, reply_markup=back_to_main_kb())

    admin_text = format_admin_new_order(
        order_id=order_id,
        user_name=callback.from_user.full_name or "Noma'lum",
        username=callback.from_user.username,
        user_id=callback.from_user.id,
        service_title=service.title,
        service_emoji=service.emoji,
        quantity=data["quantity"],
        bonus=bonus,
        target=data["instagram_target"],
        price=price,
    )

    from bot.keyboards.inline import admin_new_order_kb

    for admin_id in admin_ids:
        try:
            await bot.send_message(
                admin_id,
                admin_text,
                reply_markup=admin_new_order_kb(order_id),
            )
        except Exception:
            pass


@router.callback_query(F.data == CB_CANCEL)
async def cb_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("Bekor qilindi")
    await callback.message.edit_text(
        "❌ Amal bekor qilindi.",
        reply_markup=back_to_main_kb(),
    )
