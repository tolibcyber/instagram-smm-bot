from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

CB_MAIN = "main"
CB_INSTAGRAM = "instagram"
CB_PROFILE = "profile"
CB_BONUS = "bonus"
CB_ORDERS = "orders"
CB_HELP = "help"
CB_TOPUP = "topup"
CB_TOP = "top"

CB_SERVICE = "svc"
CB_TIER = "tier"
CB_CONFIRM = "confirm"
CB_CANCEL = "cancel"

CB_ADMIN = "adm"
CB_ADM_SERVICES = "adm_svc"
CB_ADM_SERVICE = "adm_s"
CB_ADM_TIERS = "adm_t"
CB_ADM_TIER = "adm_ti"
CB_ADM_TOGGLE_SVC = "adm_ts"
CB_ADM_TOGGLE_TIER = "adm_tt"
CB_ADM_ADD_TIER = "adm_at"
CB_ADM_BONUS = "adm_b"
CB_ADM_STATS = "adm_st"
CB_ADM_ORDERS = "adm_o"
CB_ADM_ORDER = "adm_ord"
CB_ADM_STATUS = "adm_sts"
CB_ADM_USERS = "adm_u"
CB_ADM_BALANCE = "adm_bal"
CB_ADM_BROADCAST = "adm_bc"
CB_ADM_BACK = "adm_back"
CB_ADM_DONE = "adm_done"

CB_TOPUP_CONFIRM = "topup_confirm"
CB_TOPUP_CANCEL = "topup_cancel"

# Kanal boshqaruvi
CB_ADM_CHANNELS = "adm_ch"
CB_ADM_SET_REQ  = "adm_ch_req"
CB_ADM_SET_SEC  = "adm_ch_sec"
CB_ADM_DEL_REQ  = "adm_ch_dreq"
CB_ADM_DEL_SEC  = "adm_ch_dsec"

# ── PREMIUM EMOJIS ────────────────────────────────────────────
E_CAMERA  = "<tg-emoji emoji-id='5235837920081887219'>📸</tg-emoji>"
E_USER    = "<tg-emoji emoji-id='5373012449597335010'>👤</tg-emoji>"
E_CARD    = "<tg-emoji emoji-id='5422683699130933153'>🪪</tg-emoji>"
E_GIFT    = "<tg-emoji emoji-id='5438197511846138357'>🎁</tg-emoji>"
E_BOX     = "<tg-emoji emoji-id='5388683870432410767'>📦</tg-emoji>"
E_TROPHY  = "<tg-emoji emoji-id='5409008750893734809'>🏆</tg-emoji>"
E_HELP    = "<tg-emoji emoji-id='5467666648263564704'>❓</tg-emoji>"


# ══════════════════════════════════════════════════════════════
#  REPLY KEYBOARD — pastki tugmalar (asosiy menyu)
# ══════════════════════════════════════════════════════════════

def main_menu_reply_kb() -> ReplyKeyboardMarkup:
    """Rasmdagidek pastki tugmalar — /start bosganda chiqadi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📸 Instagram xizmatlari"),
                KeyboardButton(text="👤 Profil"),
            ],
            [
                KeyboardButton(text="💳 Balans to'ldirish"),
                KeyboardButton(text="🎁 Bonus"),
            ],
            [
                KeyboardButton(text="📦 Buyurtmalarim"),
                KeyboardButton(text="🏆 Top"),
            ],
            [
                KeyboardButton(text="❓ Yordam"),
            ],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


# ══════════════════════════════════════════════════════════════
#  INLINE KEYBOARDS — ichki bo'limlar uchun
# ══════════════════════════════════════════════════════════════

def back_to_main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data=CB_MAIN)]
        ]
    )


def instagram_services_kb(services: list) -> InlineKeyboardMarkup:
    rows = []
    for svc in services:
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{svc.emoji} {svc.title}",
                    callback_data=f"{CB_SERVICE}:{svc.id}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def price_tiers_kb(service_id: int, tiers: list) -> InlineKeyboardMarkup:
    rows = []
    for tier in tiers:
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{tier.label} — {tier.price:,} so'm".replace(",", " "),
                    callback_data=f"{CB_TIER}:{tier.id}",
                )
            ]
        )
    rows.append(
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data=CB_INSTAGRAM)]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_order_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=CB_CONFIRM),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data=CB_CANCEL),
            ]
        ]
    )


def cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data=CB_CANCEL)]
        ]
    )


def topup_kb(admin_username: str = "TolibDev") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Chekni yubordim",
                    callback_data=CB_TOPUP_CONFIRM,
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"💬 Admin: @{admin_username}",
                    url=f"https://t.me/{admin_username}",
                )
            ],
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data=CB_MAIN)],
        ]
    )


def topup_receipt_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data=CB_CANCEL)]
        ]
    )


# ══════════════════════════════════════════════════════════════
#  ADMIN INLINE KEYBOARDS
# ══════════════════════════════════════════════════════════════

def admin_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Statistika", callback_data=CB_ADM_STATS),
                InlineKeyboardButton(text="📦 Buyurtmalar", callback_data=CB_ADM_ORDERS),
            ],
            [
                InlineKeyboardButton(text="📋 Xizmatlar", callback_data=CB_ADM_SERVICES),
                InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data=CB_ADM_USERS),
            ],
            [
                InlineKeyboardButton(text="🎁 Bonus sozlamalari", callback_data=CB_ADM_BONUS),
                InlineKeyboardButton(text="📢 Xabar yuborish", callback_data=CB_ADM_BROADCAST),
            ],
            [
                InlineKeyboardButton(text="📡 Kanallar", callback_data=CB_ADM_CHANNELS),
            ],
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data=CB_MAIN)],
        ]
    )


def admin_services_kb(services: list) -> InlineKeyboardMarkup:
    rows = []
    for svc in services:
        status = "✅" if svc.is_active else "❌"
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{status} {svc.emoji} {svc.title}",
                    callback_data=f"{CB_ADM_SERVICE}:{svc.id}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_service_kb(service_id: int, is_active: bool) -> InlineKeyboardMarkup:
    toggle_text = "❌ O'chirish" if is_active else "✅ Yoqish"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💰 Narxlar", callback_data=f"{CB_ADM_TIERS}:{service_id}"),
            ],
            [
                InlineKeyboardButton(text="✏️ Nom", callback_data=f"{CB_ADM_SERVICE}:edit_title:{service_id}"),
                InlineKeyboardButton(text="📝 Tavsif", callback_data=f"{CB_ADM_SERVICE}:edit_desc:{service_id}"),
            ],
            [
                InlineKeyboardButton(text="📉 Min miqdor", callback_data=f"{CB_ADM_SERVICE}:edit_min:{service_id}"),
                InlineKeyboardButton(text="🎁 Maxsus bonus", callback_data=f"{CB_ADM_SERVICE}:edit_bonus:{service_id}"),
            ],
            [
                InlineKeyboardButton(text=toggle_text, callback_data=f"{CB_ADM_TOGGLE_SVC}:{service_id}"),
            ],
            [InlineKeyboardButton(text="◀️ Xizmatlar", callback_data=CB_ADM_SERVICES)],
        ]
    )


def admin_tiers_kb(service_id: int, tiers: list) -> InlineKeyboardMarkup:
    rows = []
    for tier in tiers:
        status = "✅" if tier.is_active else "❌"
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{status} {tier.label} — {tier.price:,} so'm".replace(",", " "),
                    callback_data=f"{CB_ADM_TIER}:{tier.id}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="➕ Narx qo'shish", callback_data=f"{CB_ADM_ADD_TIER}:{service_id}")])
    rows.append([InlineKeyboardButton(text="◀️ Xizmat", callback_data=f"{CB_ADM_SERVICE}:{service_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_tier_kb(tier_id: int, service_id: int, is_active: bool) -> InlineKeyboardMarkup:
    toggle_text = "❌ O'chirish" if is_active else "✅ Yoqish"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📦 Miqdor", callback_data=f"{CB_ADM_TIER}:qty:{tier_id}"),
                InlineKeyboardButton(text="💰 Narx", callback_data=f"{CB_ADM_TIER}:price:{tier_id}"),
            ],
            [
                InlineKeyboardButton(text="🏷 Label", callback_data=f"{CB_ADM_TIER}:label:{tier_id}"),
                InlineKeyboardButton(text=toggle_text, callback_data=f"{CB_ADM_TOGGLE_TIER}:{tier_id}"),
            ],
            [InlineKeyboardButton(text="◀️ Narxlar", callback_data=f"{CB_ADM_TIERS}:{service_id}")],
        ]
    )


def admin_orders_kb(orders: list) -> InlineKeyboardMarkup:
    rows = []
    for order in orders[:15]:
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"#{order.id} — {order.status}",
                    callback_data=f"{CB_ADM_ORDER}:{order.id}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_new_order_kb(order_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Bajarildi", callback_data=f"{CB_ADM_DONE}:{order_id}")],
            [
                InlineKeyboardButton(text="🔄 Jarayonda", callback_data=f"{CB_ADM_STATUS}:processing:{order_id}"),
                InlineKeyboardButton(text="❌ Bekor", callback_data=f"{CB_ADM_STATUS}:cancelled:{order_id}"),
            ],
        ]
    )


def admin_new_payment_kb(user_id: int, amount: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"✅ {amount:,} so'm tasdiqlash".replace(",", " "),
                    callback_data=f"pay_approve:{user_id}:{amount}",
                )
            ],
            [InlineKeyboardButton(text="❌ Rad etish", callback_data=f"pay_reject:{user_id}")],
        ]
    )


def admin_order_status_kb(order_id: int, status: str = "pending") -> InlineKeyboardMarkup:
    rows = []
    if status in ("pending", "processing"):
        rows.append([InlineKeyboardButton(text="✅ Buyurtma bajarildi", callback_data=f"{CB_ADM_DONE}:{order_id}")])
    if status == "pending":
        rows.append([InlineKeyboardButton(text="🔄 Jarayonda", callback_data=f"{CB_ADM_STATUS}:processing:{order_id}")])
    if status in ("pending", "processing"):
        rows.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"{CB_ADM_STATUS}:cancelled:{order_id}")])
    rows.append([InlineKeyboardButton(text="◀️ Buyurtmalar", callback_data=CB_ADM_ORDERS)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_channels_kb(required: str, secret: str) -> InlineKeyboardMarkup:
    req_text  = f"✅ Majburiy: {required}" if required else "➕ Majburiy kanal qo'shish"
    sec_text  = f"🔐 Maxfiy: {secret}"    if secret  else "➕ Maxfiy kanal qo'shish"
    rows = [
        [InlineKeyboardButton(text=req_text,  callback_data=CB_ADM_SET_REQ)],
        [InlineKeyboardButton(text=sec_text,  callback_data=CB_ADM_SET_SEC)],
    ]
    if required:
        rows.append([InlineKeyboardButton(text="🗑 Majburiy kanalni o'chirish", callback_data=CB_ADM_DEL_REQ)])
    if secret:
        rows.append([InlineKeyboardButton(text="🗑 Maxfiy kanalni o'chirish",   callback_data=CB_ADM_DEL_SEC)])
    rows.append([InlineKeyboardButton(text="◀️ Admin", callback_data=CB_ADMIN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)
