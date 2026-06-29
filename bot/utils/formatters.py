# ── PREMIUM EMOJIS ────────────────────────────────────────────
E = {
    "xavfli": "<tg-emoji emoji-id='5467890025217661107'>‼️</tg-emoji>",
    "vaqt": "<tg-emoji emoji-id='5451732530048802485'>⏳</tg-emoji>",
    "xabar": "<tg-emoji emoji-id='5406631276042002796'>📨</tg-emoji>",
    "qoziq": "<tg-emoji emoji-id='5440480175294810918'>📌</tg-emoji>",
    "pastga": "<tg-emoji emoji-id='5470177992950946662'>👇</tg-emoji>",
    "camera":   "<tg-emoji emoji-id='5235837920081887219'>📸</tg-emoji>",
    "user":     "<tg-emoji emoji-id='5373012449597335010'>👤</tg-emoji>",
    "id":       "<tg-emoji emoji-id='6323600780783781848'>🆔</tg-emoji>",
    "badge":    "<tg-emoji emoji-id='6323147520000132727'>📛</tg-emoji>",
    "card":     "<tg-emoji emoji-id='5445353829304387411'>💳</tg-emoji>",
    "calendar": "<tg-emoji emoji-id='5413879192267805083'>🗓</tg-emoji>",
    "box":      "<tg-emoji emoji-id='5388683870432410767'>📦</tg-emoji>",
    "chart":    "<tg-emoji emoji-id='5431577498364158238'>📊</tg-emoji>",
    "money":    "<tg-emoji emoji-id='5375296873982604963'>💰</tg-emoji>",
    "link":     "<tg-emoji emoji-id='5375129357373165375'>🔗</tg-emoji>",
    "help":     "<tg-emoji emoji-id='5467666648263564704'>❓</tg-emoji>",
    "one":      "<tg-emoji emoji-id='5260585457216938662'>1️⃣</tg-emoji>",
    "two":      "<tg-emoji emoji-id='5364172354635196283'>2️⃣</tg-emoji>",
    "three":    "<tg-emoji emoji-id='5260406468749843414'>3️⃣</tg-emoji>",
    "four":     "<tg-emoji emoji-id='5258410159360727854'>4️⃣</tg-emoji>",
    "five":     "<tg-emoji emoji-id='5260731292831474227'>5️⃣</tg-emoji>",
    "gift":     "<tg-emoji emoji-id='5438197511846138357'>🎁</tg-emoji>",
    "star":     "<tg-emoji emoji-id='5440527282496115271'>🌟</tg-emoji>",
    "dev":      "<tg-emoji emoji-id='5190498849440931467'>👨‍💻</tg-emoji>",
    "list":     "<tg-emoji emoji-id='5352765106180610755'>📋</tg-emoji>",
    "warn":     "<tg-emoji emoji-id='5440603840288165037'>⚠️</tg-emoji>",
    "check":    "<tg-emoji emoji-id='5886277285035644362'>✅</tg-emoji>",
    "party":    "<tg-emoji emoji-id='5436040291507247633'>🎉</tg-emoji>",
    "bell":     "<tg-emoji emoji-id='5242628160297641831'>🔔</tg-emoji>",
    "bolt":     "<tg-emoji emoji-id='5438133800301267159'>⚡</tg-emoji>",
    "trophy":   "<tg-emoji emoji-id='5409008750893734809'>🏆</tg-emoji>",
    "gold":     "<tg-emoji emoji-id='5280735858926822987'>🥇</tg-emoji>",
    "silver":   "<tg-emoji emoji-id='5283195573812340110'>🥈</tg-emoji>",
    "bronze":   "<tg-emoji emoji-id='5282750778409233531'>🥉</tg-emoji>",
    "pin":      "<tg-emoji emoji-id='5438108558778469103'>📍</tg-emoji>",
    "cross":    "<tg-emoji emoji-id='5465665476971471368'>❌</tg-emoji>",
}


def format_money(amount: int) -> str:
    return f"{amount:,}".replace(",", " ")


def format_service_header(title: str, emoji: str, description: str) -> str:
    return (
        f"{emoji} <b>{title}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"{description}\n"
    )


def format_tier_line(quantity: int, price: int, label: str) -> str:
    per_1000 = int(price / quantity * 1000) if quantity else 0
    return (
        f"• <b>{label}</b> — <code>{format_money(price)}</code> so'm\n"
        f"  <i>(1000 ta ≈ {format_money(per_1000)} so'm)</i>"
    )


def format_order_summary(
    service_title: str,
    service_emoji: str,
    quantity: int,
    price: int,
    bonus: int,
    target: str,
    balance: int,
) -> str:
    lines = [
        f"{E['list']} <b>Buyurtma tasdiqlash</b>",
        f"━━━━━━━━━━━━━━━━",
        f"{service_emoji} Xizmat: <b>{service_title}</b>",
        f"{E['box']} Miqdor: <b>{format_money(quantity)}</b> ta",
    ]
    if bonus > 0:
        lines.append(f"{E['gift']} Maxsus kun bonusi: <b>+{format_money(bonus)}</b> ta")
        lines.append(f"{E['chart']} Jami: <b>{format_money(quantity + bonus)}</b> ta")
    lines.extend([
        f"{E['money']} Narxi: <b>{format_money(price)}</b> so'm",
        f"{E['link']} Instagram: <code>{target}</code>",
        f"{E['card']} Balansingiz: <b>{format_money(balance)}</b> so'm",
    ])
    if balance < price:
        lines.append(
            f"\n{E['warn']} Balans yetarli emas! "
            f"Yetishmaydi: <b>{format_money(price - balance)}</b> so'm"
        )
    return "\n".join(lines)


def format_order_accepted_user(
    order_id: int,
    service_title: str,
    service_emoji: str,
    quantity: int,
    price: int,
    bonus: int,
    target: str,
) -> str:
    bonus_block = ""
    if bonus > 0:
        bonus_block = (
            f"\n{E['gift']} Maxsus kun bonusi: <b>+{format_money(bonus)}</b> ta\n"
            f"{E['chart']} Jami yetkaziladi: <b>{format_money(quantity + bonus)}</b> ta"
        )

    return (
        f"{E['check']} <b>Buyurtmangiz qabul qilindi!</b>\n"
        f"╭──────────────────╮\n"
        f"│  {E['list']} Zakaz #{order_id:<8}│\n"
        f"╰──────────────────╯\n\n"
        f"{service_emoji} <b>{service_title}</b>\n"
        f"{E['box']} Miqdor: <b>{format_money(quantity)}</b> ta"
        f"{bonus_block}\n"
        f"{E['link']} Manzil: <code>{target}</code>\n"
        f"{E['money']} To'lov: <b>{format_money(price)}</b> so'm\n\n"
        f"⏳ <b>Admin javobini kuting...</b>\n"
        f"<i>Nakrutka bajarilgach sizga xabar beramiz.</i>\n\n"
        f"{E['list']} Holat: <b>🕐 Kutilmoqda</b>"
    )


def format_order_completed_user(
    order_id: int,
    service_title: str,
    service_emoji: str,
    quantity: int,
    bonus: int,
    target: str,
) -> str:
    total = quantity + bonus
    bonus_line = ""
    if bonus > 0:
        bonus_line = f"\n{E['gift']} Bonus bilan jami: <b>{format_money(total)}</b> ta"

    return (
        f"{E['party']} <b>Buyurtmangiz bajarildi!</b>\n"
        f"━━━━━━━━━━━━━━━━\n\n"
        f"{E['list']} Zakaz: <b>#{order_id}</b>\n"
        f"{service_emoji} {service_title}: <b>{format_money(quantity)}</b> ta"
        f"{bonus_line}\n"
        f"{E['link']} <code>{target}</code>\n\n"
        f"{E['check']} Nakrutka muvaffaqiyatli yetkazildi!\n"
        f"Rahmat, bizni tanlaganingiz uchun! 💜"
    )


def format_admin_new_order(
    order_id: int,
    user_name: str,
    username: str | None,
    user_id: int,
    service_title: str,
    service_emoji: str,
    quantity: int,
    bonus: int,
    target: str,
    price: int,
) -> str:
    username_line = f"@{username}" if username else "username yo'q"
    bonus_line = f"\n{E['gift']} Bonus: +{format_money(bonus)} ta" if bonus else ""

    return (
        f"{E['bell']} <b>YANGI ZAYAVKA #{order_id}</b>\n"
        f"━━━━━━━━━━━━━━━━\n\n"
        f"{E['user']} Mijoz: <b>{user_name}</b>\n"
        f"{E['badge']} {username_line}\n"
        f"{E['id']} <code>{user_id}</code>\n\n"
        f"{service_emoji} <b>{service_title}</b>\n"
        f"{E['box']} {format_money(quantity)} ta{bonus_line}\n"
        f"{E['link']} {target}\n"
        f"{E['money']} {format_money(price)} so'm\n\n"
        f"{E['bolt']} Nakrutka qiling, keyin tugmani bosing:"
    )


def format_top_users(users: list, current_user_id: int | None = None) -> str:
    if not users:
        return (
            f"{E['trophy']} <b>Top foydalanuvchilar</b>\n"
            f"━━━━━━━━━━━━━━━━\n\n"
            f"Hozircha reyting bo'sh."
        )

    medals = [E["gold"], E["silver"], E["bronze"]]
    lines = [
        f"{E['trophy']} <b>Top foydalanuvchilar</b>",
        f"━━━━━━━━━━━━━━━━",
        f"<i>Eng ko'p buyurtma berganlar</i>\n",
    ]

    my_rank = None
    for idx, u in enumerate(users, start=1):
        medal = medals[idx - 1] if idx <= 3 else f"{idx}."
        name = u["full_name"] or "Foydalanuvchi"
        orders = u["order_count"]
        spent = format_money(u["total_spent"])
        marker = " ◀️ Siz" if u["id"] == current_user_id else ""
        if u["id"] == current_user_id:
            my_rank = idx
        lines.append(
            f"{medal} <b>{name}</b>{marker}\n"
            f"   {E['box']} {orders} ta buyurtma · {E['money']} {spent} so'm"
        )

    if my_rank:
        lines.append(f"\n{E['pin']} Sizning o'rningiz: <b>#{my_rank}</b>")
    elif current_user_id:
        lines.append("\n<i>Reytingga kirish uchun buyurtma bering!</i>")

    return "\n".join(lines)
