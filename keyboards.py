from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_menu_kb() -> ReplyKeyboardMarkup:
    buttons = [
        [
            KeyboardButton(text="\U0001f4cb Buyurtma berish"),
            KeyboardButton(text="\U0001f4c2 Buyurtmalarim"),
        ],
        [
            KeyboardButton(text="\U0001f4bc Portfolio"),
            KeyboardButton(text="\U0001f4de Aloqa"),
        ],
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def services_inline_kb() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text="\U0001f4ca Taqdimot yaratish",
                callback_data="service_presentation",
            )
        ],
        [
            InlineKeyboardButton(
                text="\U0001f3ac Video montaj",
                callback_data="service_video",
            )
        ],
        [
            InlineKeyboardButton(
                text="\U0001f4dd Dedlayn/Topshiriq",
                callback_data="service_deadline",
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_order_kb() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text="\u2705 Tasdiqlash", callback_data="order_confirm"
            ),
            InlineKeyboardButton(
                text="\u274c Bekor qilish", callback_data="order_cancel"
            ),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def admin_order_actions_kb(order_id: int, status: str = "new") -> InlineKeyboardMarkup:
    buttons = []

    if status == "new":
        buttons.append([
            InlineKeyboardButton(
                text="\U0001f4b0 Narx belgilash",
                callback_data=f"admin_price_{order_id}",
            ),
            InlineKeyboardButton(
                text="\u274c Rad etish",
                callback_data=f"admin_reject_{order_id}",
            ),
        ])
    elif status == "pending_payment":
        buttons.append([
            InlineKeyboardButton(
                text="\u2705 To'lovni tasdiqlash",
                callback_data=f"admin_paid_{order_id}",
            ),
            InlineKeyboardButton(
                text="\u274c Rad etish",
                callback_data=f"admin_reject_{order_id}",
            ),
        ])
    elif status == "in_progress":
        buttons.append([
            InlineKeyboardButton(
                text="\U0001f4e4 Fayl yuborish",
                callback_data=f"admin_deliver_{order_id}",
            ),
        ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def admin_panel_kb() -> ReplyKeyboardMarkup:
    buttons = [
        [
            KeyboardButton(text="\U0001f4cb Yangi buyurtmalar"),
            KeyboardButton(text="\U0001f4c8 Faol buyurtmalar"),
        ],
        [
            KeyboardButton(text="\U0001f519 Orqaga"),
        ],
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def contact_request_kb() -> ReplyKeyboardMarkup:
    buttons = [
        [
            KeyboardButton(text="\U0001f4f1 Telefon raqamni yuborish", request_contact=True)
        ],
        [KeyboardButton(text="\u274c Bekor qilish")],
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)


def cancel_kb() -> ReplyKeyboardMarkup:
    buttons = [
        [KeyboardButton(text="\u274c Bekor qilish")],
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
