from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, ContentType, Message

from bot.database.db import Database
from bot.keyboards.inline import (
    CB_CANCEL,
    CB_TOPUP,
    admin_new_payment_kb,
    back_to_main_kb,
    topup_receipt_kb,
)
from bot.utils.formatters import format_money, E

router = Router()

CARD_NUMBER    = "9860 1606 2739 5017"
CARD_OWNER     = "Tolib Mardonov"
ADMIN_USERNAME = "TolibDev"
MIN_TOPUP      = 5_000


class PaymentStates(StatesGroup):
    waiting_amount  = State()
    waiting_receipt = State()


def _topup_text() -> str:
    return (
        f"{E['card']} <b>Balans to'ldirish</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏦 Karta raqami:\n"
        f"<code>{CARD_NUMBER}</code>\n"
        f"{E['user']} Egasi: <b>{CARD_OWNER}</b>\n\n"
        f"💡 <b>Qanday to'ldirish kerak?</b>\n"
        f"{E['one']} Yuqoridagi kartaga pul o'tkazing\n"
        f"{E['two']} Quyida to'lagan summani yozing\n"
        f"{E['three']} To'lov chekini yuboring\n"
        f"{E['four']} Admin tasdiqlaydi — balansingiz to'ldiriladi {E['check']}\n\n"
        f"{E['qoziq']} Minimal summa: <b>{format_money(MIN_TOPUP)} so'm</b>\n\n"
        f"{E['pastga']} To'lagan summani yozing (faqat raqam):"
    )


# ── 1. REPLY TUGMA ────────────────────────────────────────────
@router.message(F.text == "💳 Balans to'ldirish")
async def msg_topup(message: Message, state: FSMContext) -> None:
    await state.set_state(PaymentStates.waiting_amount)
    await message.answer(_topup_text(), reply_markup=topup_receipt_kb())


# ── 1b. INLINE CALLBACK ───────────────────────────────────────
@router.callback_query(F.data == CB_TOPUP)
async def cb_topup(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(PaymentStates.waiting_amount)
    await callback.message.edit_text(_topup_text(), reply_markup=topup_receipt_kb())


# ── 2. SUMMA KIRITISH ─────────────────────────────────────────
@router.message(PaymentStates.waiting_amount)
async def process_amount(message: Message, state: FSMContext) -> None:
    text = message.text.strip() if message.text else ""
    if not text.isdigit():
        await message.answer(
            f"{E['warn']} Faqat raqam kiriting!\nMasalan: <code>50000</code>",
            reply_markup=topup_receipt_kb(),
        )
        return

    amount = int(text)
    if amount < MIN_TOPUP:
        await message.answer(
            f"{E['warn']} Minimal to'lov summasi: <b>{format_money(MIN_TOPUP)} so'm</b>\n"
            f"Katta summa kiriting:",
            reply_markup=topup_receipt_kb(),
        )
        return

    await state.update_data(amount=amount)
    await state.set_state(PaymentStates.waiting_receipt)
    await message.answer(
        f"{E['check']} Summa: <b>{format_money(amount)} so'm</b>\n\n"
        f"{E['camera']} Endi <b>to'lov cheki (screenshot)</b>ni yuboring.\n"
        f"<i>Cheksiz arizalar qabul qilinmaydi.</i>",
        reply_markup=topup_receipt_kb(),
    )


# ── 3. CHEK QABUL QILISH ──────────────────────────────────────
@router.message(PaymentStates.waiting_receipt, F.content_type == ContentType.PHOTO)
async def process_receipt(
    message: Message,
    state: FSMContext,
    db: Database,
    bot: Bot,
    admin_ids: tuple[int, ...],
) -> None:
    data = await state.get_data()
    amount = data.get("amount", 0)
    await state.clear()

    user = message.from_user
    username = f"@{user.username}" if user.username else "username yo'q"

    await message.answer(
        f"{E['xabar']} <b>Arizangiz qabul qilindi!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{E['money']} Summa: <b>{format_money(amount)} so'm</b>\n\n"
        f"{E['vaqt']} Admin tez orada balansingizni to'ldiradi.\n"
        f"Odatda 5–30 daqiqa ichida.",
        reply_markup=back_to_main_kb(),
    )

    caption = (
        f"{E['card']} <b>Yangi to'lov arizasi!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{E['user']} {user.full_name} ({username})\n"
        f"{E['id']} ID: <code>{user.id}</code>\n"
        f"{E['money']} Summa: <b>{format_money(amount)} so'm</b>"
    )

    for admin_id in admin_ids:
        try:
            await bot.send_photo(
                admin_id,
                photo=message.photo[-1].file_id,
                caption=caption,
                reply_markup=admin_new_payment_kb(user.id, amount),
            )
        except Exception:
            pass


@router.message(PaymentStates.waiting_receipt)
async def process_receipt_wrong(message: Message) -> None:
    await message.answer(
        f"{E['camera']} Iltimos, <b>rasm (screenshot)</b> yuboring!\n"
        f"Matn yoki fayl qabul qilinmaydi.",
        reply_markup=topup_receipt_kb(),
    )


# ── 4. ADMIN TASDIQLAYDI / RAD ETADI ─────────────────────────
@router.callback_query(F.data.startswith("pay_approve:"))
async def admin_approve_payment(
    callback: CallbackQuery,
    db: Database,
    bot: Bot,
    admin_ids: tuple[int, ...],
) -> None:
    if callback.from_user.id not in admin_ids:
        await callback.answer("Ruxsat yo'q!", show_alert=True)
        return

    parts = callback.data.split(":")
    target_user_id = int(parts[1])
    amount = int(parts[2])

    new_balance = await db.add_balance(
        target_user_id, amount, "Admin tomonidan tasdiqlangan to'lov"
    )

    try:
        await bot.send_message(
            target_user_id,
            f"{E['check']} <b>Balansingiz to'ldirildi!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"{E['money']} Qo'shildi: <b>+{format_money(amount)} so'm</b>\n"
            f"{E['card']} Joriy balans: <b>{format_money(new_balance)} so'm</b>\n\n"
            f"Xarid qilishingiz mumkin! {E['party']}",
        )
    except Exception:
        pass

    await callback.answer("✅ To'lov tasdiqlandi!", show_alert=True)
    await callback.message.edit_caption(
        caption=(
            callback.message.caption + "\n\n"
            f"{E['check']} <b>TASDIQLANDI</b> — @{callback.from_user.username or 'admin'}\n"
            f"{E['money']} {format_money(amount)} so'm qo'shildi."
        )
    )


@router.callback_query(F.data.startswith("pay_reject:"))
async def admin_reject_payment(
    callback: CallbackQuery,
    bot: Bot,
    admin_ids: tuple[int, ...],
) -> None:
    if callback.from_user.id not in admin_ids:
        await callback.answer("Ruxsat yo'q!", show_alert=True)
        return

    target_user_id = int(callback.data.split(":")[1])

    try:
        await bot.send_message(
            target_user_id,
            f"{E['cross']} <b>To'lovingiz rad etildi.</b>\n\n"
            f"Sabab: chek noto'g'ri yoki summa mos kelmadi.\n"
            f"Muammo bo'lsa: @{ADMIN_USERNAME} ga yozing.",
        )
    except Exception:
        pass

    await callback.answer("❌ Rad etildi", show_alert=True)
    await callback.message.edit_caption(
        caption=(
            callback.message.caption + "\n\n"
            f"{E['cross']} <b>RAD ETILDI</b> — @{callback.from_user.username or 'admin'}"
        )
    )
