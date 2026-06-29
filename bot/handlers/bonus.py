from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database.db import Database
from bot.keyboards.inline import CB_BONUS, back_to_main_kb
from bot.utils.formatters import format_money, E

router = Router()

CLAIM_KB = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Kunlik bonusni olish", callback_data="claim_bonus")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main")],
    ]
)


async def _bonus_text(db: Database) -> str:
    daily_amount = await db.get_daily_bonus_amount()
    is_secret = await db.is_secret_day()
    secret_hint = (
        f"\n\n{E['star']} <b>BUGUN MAXSUS KUN!</b>\nHar bir buyurtmaga qo'shimcha bonus! {E['party']}"
        if is_secret else
        f"\n\n🔮 Maxsus kun qaysi kun ekanligi sir — buyurtma berganingizda bilasiz!"
    )
    return (
        f"{E['gift']} <b>Bonus tizimi</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{E['calendar']} <b>Kunlik bonus:</b> +{format_money(daily_amount)} so'm\n"
        f"Har kuni bir marta olish mumkin.\n"
        f"{secret_hint}"
    )


@router.message(Command("bonus"))
@router.message(F.text == "🎁 Bonus")
async def msg_bonus(message: Message, db: Database) -> None:
    text = await _bonus_text(db)
    await message.answer(text, reply_markup=CLAIM_KB)


@router.callback_query(F.data == CB_BONUS)
async def cb_bonus(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    text = await _bonus_text(db)
    await callback.message.edit_text(text, reply_markup=CLAIM_KB)


@router.callback_query(F.data == "claim_bonus")
async def cb_claim_bonus(callback: CallbackQuery, db: Database) -> None:
    success, msg, balance = await db.claim_daily_bonus(callback.from_user.id)
    await callback.answer(msg, show_alert=True)

    daily_amount = await db.get_daily_bonus_amount()
    is_secret = await db.is_secret_day()
    secret_hint = (
        f"\n\n{E['star']} <b>BUGUN MAXSUS KUN!</b>\nHar bir buyurtmaga qo'shimcha bonus! {E['party']}"
        if is_secret else
        f"\n\n🔮 Maxsus kun qaysi kun ekanligi sir — buyurtma berganingizda bilasiz!"
    )
    text = (
        f"{E['gift']} <b>Bonus tizimi</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{E['calendar']} <b>Kunlik bonus:</b> +{format_money(daily_amount)} so'm\n"
        f"{E['card']} Balansingiz: <b>{format_money(balance)}</b> so'm\n"
        f"{secret_hint}"
    )
    await callback.message.edit_text(text, reply_markup=CLAIM_KB)
