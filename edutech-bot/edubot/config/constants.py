"""Static constants used across the bot."""

from typing import Dict


EMOJIS: Dict[str, str] = {
    "check": "✅",
    "warning": "⚠️",
    "soon": "🔜",
    "money": "💳",
    "wave": "👋",
    "book": "📚",
}


LEVEL_LABELS: Dict[str, str] = {
    "0dan": "0 dan boshlayman (mutlaq boshlang'ich)",
    "A1": "A1 — biroz bilaman",
    "A2": "A2 — oddiy gaplasha olaman",
    "B1": "B1 — o'rta daraja",
    "B2": "B2 — yuqori daraja",
    "C1": "C1 — deyarli professional",
}


MESSAGES: Dict[str, str] = {
    "welcome": (
        f"{EMOJIS['wave']} Assalomu alaykum!\n\n"
        "Nemis tili kursi uchun ro'yxatdan o'tish botiga xush kelibsiz."
    ),
    "ask_name": (
        "Iltimos, to'liq ismingizni yozib yuboring.\n\n"
        "Masalan: *Ali Valiyev*"
    ),
    "ask_level": f"{EMOJIS['book']} Hozirgi nemis tili darajangizni tanlang.",
    "ask_group": "Quyidagi ro'yxatdan o'zingizga mos guruhni tanlang.",
    "ask_phone": (
        "Telefon raqamingizni yuboring yoki tugma orqali ulashing.\n\n"
        "Format: +998901234567"
    ),
    "success": (
        f"{EMOJIS['check']} Xabaringiz qabul qilindi!\n\n"
        "Tez orada administrator siz bilan bog'lanadi."
    ),
}
