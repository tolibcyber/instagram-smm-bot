# Instagram SMM Bot

Telegram bot — Instagram uchun obunachi, like va prosmotr (ko'rish) xizmatlarini sotish.

## Imkoniyatlar

### Foydalanuvchi
- `/start` — bosh menyu
- **Instagram** bo'limi: Obunachi, Like, Prosmotr
- 5 ta narx paketi (500, 1000, 2000, 3000, 5000)
- Minimal buyurtma: 500 ta
- Kunlik bonus: 100 so'm (har kuni 1 marta)
- Maxsus kun: haftada 1 kun random tanlanadi, har buyurtmaga +500 bonus
- Profil, buyurtmalar tarixi, balans

### Admin panel
- Xizmatlar nomi, tavsifi, min miqdor, bonus miqdorini o'zgartirish
- Narx paketlarini qo'shish/o'zgartirish/o'chirish
- Buyurtmalarni boshqarish (kutilmoqda → jarayonda → bajarildi)
- Foydalanuvchi balansini to'ldirish
- Statistika
- Barcha foydalanuvchilarga xabar yuborish

## O'rnatish

### 1. BotFather dan token oling
Telegramda [@BotFather](https://t.me/BotFather) ga `/newbot` yuboring.

### 2. Admin ID ni toping
[@userinfobot](https://t.me/userinfobot) ga yozing — ID ni oling.

### 3. Sozlang

```bash
cd instagram-smm-bot
copy .env.example .env
```

`.env` faylini tahrirlang:

```env
BOT_TOKEN=123456:ABC-DEF...
ADMIN_IDS=123456789
PAYMENT_CHANNEL=@your_channel
```

### 4. Kutubxonalarni o'rnating

```bash
python -m pip install -r requirements.txt
```

### 5. Ishga tushiring

```bash
python run.py
```

## Standart narxlar

| Xizmat | 500 | 1000 | 2000 | 3000 | 5000 |
|--------|-----|------|------|------|------|
| Obunachi | 12 500 | 25 000 | 50 000 | 75 000 | 125 000 |
| Like | 8 000 | 15 000 | 28 000 | 40 000 | 65 000 |
| Prosmotr | 5 000 | 9 000 | 17 000 | 24 000 | 38 000 |

Admin panel orqali istalgan vaqtda o'zgartirish mumkin.

## Admin buyruqlari

- `/admin` — admin panel ochish
- Bot ichida **⚙️ Admin panel** tugmasi ham mavjud

## Qo'shimcha g'oyalar (keyingi bosqich)

1. **Referral tizimi** — do'stini taklif qilsa, ikkalasi bonus oladi
2. **Payme / Click** avtomatik to'lov integratsiyasi
3. **SMM panel API** (smmpanel.uz kabi) — buyurtmalar avtomatik bajariladi
4. **Promokodlar** — reklama kampaniyalari uchun
5. **VIP darajalar** — ko'p buyurtma berganlar uchun chegirma
6. **Telegram Stars** orqali to'lov

## Struktura

```
instagram-smm-bot/
├── bot/
│   ├── config.py          # Sozlamalar
│   ├── main.py            # Bot ishga tushirish
│   ├── states.py          # FSM holatlar
│   ├── database/
│   │   ├── db.py          # SQLite operatsiyalar
│   │   └── models.py      # Modellar va default ma'lumotlar
│   ├── handlers/
│   │   ├── start.py       # /start
│   │   ├── user.py        # Menyu, profil
│   │   ├── order.py       # Buyurtma jarayoni
│   │   ├── bonus.py       # Bonus tizimi
│   │   └── admin.py       # Admin panel
│   ├── keyboards/
│   │   └── inline.py      # Tugmalar
│   └── utils/
│       └── formatters.py  # Matn formatlash
├── data/                  # SQLite bazasi (avtomatik yaratiladi)
├── .env.example
├── requirements.txt
└── run.py
```

## Texnologiyalar

- Python 3.11+
- [aiogram 3](https://docs.aiogram.dev/) — Telegram Bot API
- SQLite — ma'lumotlar bazasi
