import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

from states import OrderState
from keyboards import (
    main_menu_kb,
    services_inline_kb,
    confirm_order_kb,
    contact_request_kb,
    cancel_kb,
)
from database import add_user, create_order, get_orders_by_user
from config import STATUS_LABELS
from utils import escape_md, SERVICE_NAMES

user_router = Router()


@user_router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    await add_user(user.id, user.username or "", user.full_name or "")

    greeting = (
        f"\U0001f44b *Assalomu alaykum, {escape_md(user.first_name)}\\!*\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\U0001f3af *Professional xizmatlar botiga xush kelibsiz\\!*\n"
        f"\n"
        f"\U0001f4cc Men sizga quyidagi xizmatlarda yordam bera olaman:\n"
        f"\n"
        f"  \U0001f4ca Taqdimot yaratish\n"
        f"  \U0001f3ac Video montaj\n"
        f"  \U0001f4dd Dedlayn/Topshiriq bajarish\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\u2b07\ufe0f Quyidagi menyu orqali boshlang:"
    )
    await message.answer(greeting, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=main_menu_kb())


@user_router.message(F.text == "\U0001f4cb Buyurtma berish")
async def order_start(message: Message, state: FSMContext):
    await state.clear()
    text = (
        "\U0001f6d2 *Xizmat turini tanlang:*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "Quyidagi xizmatlardan birini tanlang:"
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=services_inline_kb())


@user_router.callback_query(F.data.startswith("service_"))
async def service_selected(callback: CallbackQuery, state: FSMContext):
    service_type = callback.data
    service_name = SERVICE_NAMES.get(service_type, service_type)
    await state.update_data(service_type=service_type, service_name=service_name)
    await state.set_state(OrderState.waiting_brief)

    text = (
        f"\u2705 Siz tanlagan xizmat: *{escape_md(service_name)}*\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\U0001f4dd *Vazifani tasvirlang:*\n"
        f"\n"
        f"Nima qilish kerakligini batafsil yozing\\.\n"
        f"Masalan: mavzu, hajm, maxsus talablar\\.\\.\\."
    )
    await callback.message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=cancel_kb())
    await callback.answer()


@user_router.message(OrderState.waiting_brief, F.text == "\u274c Bekor qilish")
async def cancel_order_brief(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "\u274c *Buyurtma bekor qilindi*",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=main_menu_kb(),
    )


@user_router.message(OrderState.waiting_brief, F.text)
async def process_brief(message: Message, state: FSMContext):
    await state.update_data(brief=message.text)
    await state.set_state(OrderState.waiting_deadline)

    text = (
        "\U0001f4c5 *Muddatni kiriting:*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "Ish qachon tayyor bo'lishi kerak\\?\n"
        "Masalan: 3 kun, 1 hafta, 25\\-yanvar"
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=cancel_kb())


@user_router.message(OrderState.waiting_brief)
async def process_brief_invalid(message: Message):
    await message.answer(
        "\u26a0\ufe0f *Iltimos, matn yuboring\\!*",
        parse_mode=ParseMode.MARKDOWN_V2,
    )


@user_router.message(OrderState.waiting_deadline, F.text == "\u274c Bekor qilish")
async def cancel_order_deadline(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "\u274c *Buyurtma bekor qilindi*",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=main_menu_kb(),
    )


@user_router.message(OrderState.waiting_deadline, F.text)
async def process_deadline(message: Message, state: FSMContext):
    await state.update_data(deadline=message.text)
    await state.set_state(OrderState.waiting_phone)

    text = (
        "\U0001f4f1 *Telefon raqamingizni yuboring:*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "Siz bilan bog'lanishimiz uchun telefon\n"
        "raqamingizni yuboring\\."
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=contact_request_kb())


@user_router.message(OrderState.waiting_deadline)
async def process_deadline_invalid(message: Message):
    await message.answer(
        "\u26a0\ufe0f *Iltimos, matn yuboring\\!*",
        parse_mode=ParseMode.MARKDOWN_V2,
    )


@user_router.message(OrderState.waiting_phone, F.text == "\u274c Bekor qilish")
async def cancel_order_phone(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "\u274c *Buyurtma bekor qilindi*",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=main_menu_kb(),
    )


@user_router.message(OrderState.waiting_phone, F.contact)
async def process_phone_contact(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await state.set_state(OrderState.confirm)
    await show_confirmation(message, state)


@user_router.message(OrderState.waiting_phone)
async def process_phone_text(message: Message, state: FSMContext):
    phone = message.text
    await state.update_data(phone=phone)
    await state.set_state(OrderState.confirm)
    await show_confirmation(message, state)


async def show_confirmation(message: Message, state: FSMContext):
    data = await state.get_data()
    service_name = data.get("service_name", "")
    brief = data.get("brief", "")
    deadline = data.get("deadline", "")
    phone = data.get("phone", "")

    text = (
        "\U0001f4cb *Buyurtmangiz ma'lumotlari:*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        f"\U0001f3af *Xizmat:* {escape_md(service_name)}\n"
        f"\U0001f4dd *Vazifa:* {escape_md(brief)}\n"
        f"\U0001f4c5 *Muddat:* {escape_md(deadline)}\n"
        f"\U0001f4f1 *Telefon:* {escape_md(phone)}\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\u2753 *Tasdiqlaysizmi\\?*"
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=confirm_order_kb())


@user_router.callback_query(F.data == "order_confirm")
async def confirm_order(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = callback.from_user.id
    service_type = data.get("service_type", "")
    brief = data.get("brief", "")
    deadline = data.get("deadline", "")
    phone = data.get("phone", "")

    order_id = await create_order(user_id, service_type, brief, deadline, phone)
    await state.clear()

    text = (
        f"\u2705 *Buyurtmangiz qabul qilindi\\!*\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\U0001f4c4 Buyurtma raqami: *\\#{escape_md(str(order_id))}*\n"
        f"\n"
        f"\U0001f552 Tez orada admin narxni belgilaydi\n"
        f"va sizga xabar beramiz\\.\n"
        f"\n"
        f"\U0001f4ac Savollar bo'lsa, /start bosing\\."
    )
    await callback.message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=main_menu_kb())
    await callback.answer("\u2705 Buyurtma yuborildi!")

    # Notify admin
    from aiogram import Bot
    bot: Bot = callback.bot
    from config import ADMIN_IDS

    admin_text = (
        f"\U0001f514 *YANGI BUYURTMA \\#{escape_md(str(order_id))}*\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\U0001f464 *Mijoz:* {escape_md(callback.from_user.full_name)}\n"
        f"\U0001f194 *ID:* `{callback.from_user.id}`\n"
        f"\U0001f3af *Xizmat:* {escape_md(data.get('service_name', ''))}\n"
        f"\U0001f4dd *Vazifa:* {escape_md(brief)}\n"
        f"\U0001f4c5 *Muddat:* {escape_md(deadline)}\n"
        f"\U0001f4f1 *Telefon:* {escape_md(phone)}\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500"
    )

    from keyboards import admin_order_actions_kb

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                admin_text,
                parse_mode=ParseMode.MARKDOWN_V2,
                reply_markup=admin_order_actions_kb(order_id, "new"),
            )
        except Exception as e:
            logging.warning(f"Failed to send notification: {e}")


@user_router.callback_query(F.data == "order_cancel")
async def cancel_order_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        "\u274c *Buyurtma bekor qilindi*",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=main_menu_kb(),
    )
    await callback.answer()


@user_router.message(F.text == "\U0001f4c2 Buyurtmalarim")
async def my_orders(message: Message):
    orders = await get_orders_by_user(message.from_user.id)
    if not orders:
        await message.answer(
            "\U0001f4ed *Sizda hali buyurtmalar yo'q*\n\nBuyurtma berish uchun \"\U0001f4cb Buyurtma berish\" tugmasini bosing\\.",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    header = (
        "\U0001f4c2 *Sizning buyurtmalaringiz:*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
    )
    lines = []
    for order in orders:
        oid = order["id"]
        status = order["status"]
        service = SERVICE_NAMES.get(order["service_type"], order["service_type"])
        label = STATUS_LABELS.get(status, status)
        price_text = f"{order['price']} so'm" if order["price"] else "belgilanmagan"
        lines.append(
            f"\n\U0001f4c4 *\\#{escape_md(str(oid))}* \\| {escape_md(service)}\n"
            f"   \U0001f4cd Holat: {escape_md(label)}\n"
            f"   \U0001f4b0 Narx: {escape_md(price_text)}\n"
        )

    text = header + "".join(lines)
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2)


@user_router.message(F.text == "\U0001f4bc Portfolio")
async def portfolio(message: Message):
    text = (
        "\U0001f4bc *Portfolio*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\U0001f3a8 Mening ishlarim namunalari:\n"
        "\n"
        "  \U0001f4ca Taqdimotlar \\- 50\\+ loyiha\n"
        "  \U0001f3ac Video montaj \\- 30\\+ video\n"
        "  \U0001f4dd Akademik ishlar \\- 100\\+ topshiriq\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\U0001f4ac Portfolio namunalarini ko'rish uchun\n"
        "admin bilan bog'laning\\."
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2)


@user_router.message(F.text == "\U0001f4de Aloqa")
async def contact_info(message: Message):
    text = (
        "\U0001f4de *Aloqa ma'lumotlari*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\U0001f4f1 Telegram: @freelancer\\_uz\n"
        "\U0001f4e7 Email: freelancer@example\\.com\n"
        "\u23f0 Ish vaqti: 9:00 \\- 22:00\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\U0001f4ac Buyurtma berish uchun \"\U0001f4cb Buyurtma berish\"\n"
        "tugmasini bosing\\."
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2)
