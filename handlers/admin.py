from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

from states import AdminPriceState, AdminDeliverState
from keyboards import admin_panel_kb, admin_order_actions_kb, main_menu_kb
from database import (
    get_order_by_id,
    update_order_price,
    update_order_status,
    get_pending_orders,
    get_active_orders,
    mark_order_completed,
)
from config import ADMIN_IDS, STATUS_LABELS

admin_router = Router()


def escape_md(text: str) -> str:
    """Escape special characters for MarkdownV2."""
    special_chars = r"_*[]()~`>#+-=|{}.!"
    result = ""
    for char in text:
        if char in special_chars:
            result += "\\" + char
        else:
            result += char
    return result


SERVICE_NAMES = {
    "service_presentation": "\U0001f4ca Taqdimot yaratish",
    "service_video": "\U0001f3ac Video montaj",
    "service_deadline": "\U0001f4dd Dedlayn/Topshiriq",
}


@admin_router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    await state.clear()

    text = (
        "\U0001f6e1 *Admin panel*\n"
        "\n"
        "\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        "\n"
        "\U0001f4cb Buyurtmalarni boshqarish paneli\n"
        "\n"
        "Quyidagi tugmalardan foydalaning:"
    )
    await message.answer(text, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=admin_panel_kb())


@admin_router.message(F.text == "\U0001f4cb Yangi buyurtmalar")
async def show_pending_orders(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    orders = await get_pending_orders()
    if not orders:
        await message.answer(
            "\u2705 *Yangi buyurtmalar yo'q*",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    for order in orders:
        oid = order["id"]
        service = SERVICE_NAMES.get(order["service_type"], order["service_type"])
        text = (
            f"\U0001f4c4 *Buyurtma \\#{escape_md(str(oid))}*\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\U0001f464 *Mijoz ID:* `{order['user_id']}`\n"
            f"\U0001f3af *Xizmat:* {escape_md(service)}\n"
            f"\U0001f4dd *Vazifa:* {escape_md(order['brief'] or '')}\n"
            f"\U0001f4c5 *Muddat:* {escape_md(order['deadline'] or '')}\n"
            f"\U0001f4f1 *Telefon:* {escape_md(order['phone'] or '')}\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500"
        )
        await message.answer(
            text,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=admin_order_actions_kb(oid),
        )


@admin_router.message(F.text == "\U0001f4c8 Faol buyurtmalar")
async def show_active_orders(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    orders = await get_active_orders()
    if not orders:
        await message.answer(
            "\U0001f4ed *Faol buyurtmalar yo'q*",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    for order in orders:
        oid = order["id"]
        service = SERVICE_NAMES.get(order["service_type"], order["service_type"])
        status = STATUS_LABELS.get(order["status"], order["status"])
        price_text = f"{order['price']} so'm" if order["price"] else "belgilanmagan"
        text = (
            f"\U0001f4c4 *Buyurtma \\#{escape_md(str(oid))}*\n"
            f"\n"
            f"\U0001f464 *Mijoz ID:* `{order['user_id']}`\n"
            f"\U0001f3af *Xizmat:* {escape_md(service)}\n"
            f"\U0001f4cd *Holat:* {escape_md(status)}\n"
            f"\U0001f4b0 *Narx:* {escape_md(price_text)}\n"
        )
        await message.answer(
            text,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=admin_order_actions_kb(oid),
        )


@admin_router.message(F.text == "\U0001f519 Orqaga")
async def admin_back(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "\U0001f3e0 *Bosh menyu*",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=main_menu_kb(),
    )


# --- Admin: Set Price ---

@admin_router.callback_query(F.data.startswith("admin_price_"))
async def admin_set_price_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("\u26d4 Sizda ruxsat yo'q", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    await state.update_data(order_id=order_id)
    await state.set_state(AdminPriceState.waiting_price)

    text = (
        f"\U0001f4b0 *Buyurtma \\#{escape_md(str(order_id))} uchun narx kiriting:*\n"
        f"\n"
        f"Faqat raqam kiriting \\(so'mda\\)\\.\n"
        f"Masalan: 50000"
    )
    await callback.message.answer(text, parse_mode=ParseMode.MARKDOWN_V2)
    await callback.answer()


@admin_router.message(AdminPriceState.waiting_price)
async def admin_set_price_process(message: Message, state: FSMContext, bot: Bot):
    if message.from_user.id not in ADMIN_IDS:
        return

    try:
        price = int(message.text.strip().replace(" ", ""))
    except (ValueError, AttributeError):
        await message.answer(
            "\u26a0\ufe0f *Faqat raqam kiriting\\!*",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    data = await state.get_data()
    order_id = data["order_id"]
    await update_order_price(order_id, price)
    await state.clear()

    await message.answer(
        f"\u2705 *Buyurtma \\#{escape_md(str(order_id))} uchun narx belgilandi:* {escape_md(str(price))} so'm",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=admin_panel_kb(),
    )

    # Notify client
    order = await get_order_by_id(order_id)
    if order:
        client_text = (
            f"\U0001f4b3 *To'lov ma'lumotlari*\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\U0001f4c4 Buyurtma: *\\#{escape_md(str(order_id))}*\n"
            f"\U0001f4b0 Narx: *{escape_md(str(price))} so'm*\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\U0001f4b3 *To'lov usullari:*\n"
            f"\n"
            f"  \U0001f4b3 Karta: 8600 0000 0000 0000\n"
            f"  \U0001f4b1 Click/Payme orqali\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\u2705 To'lovni amalga oshirgach, admin\n"
            f"tasdiqlaydi va ishingiz boshlanadi\\!"
        )
        try:
            await bot.send_message(
                order["user_id"], client_text, parse_mode=ParseMode.MARKDOWN_V2
            )
        except Exception:
            pass


# --- Admin: Reject Order ---

@admin_router.callback_query(F.data.startswith("admin_reject_"))
async def admin_reject_order(callback: CallbackQuery, bot: Bot):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("\u26d4 Sizda ruxsat yo'q", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    await update_order_status(order_id, "cancelled")

    await callback.message.answer(
        f"\u274c *Buyurtma \\#{escape_md(str(order_id))} rad etildi*",
        parse_mode=ParseMode.MARKDOWN_V2,
    )
    await callback.answer("\u274c Rad etildi")

    # Notify client
    order = await get_order_by_id(order_id)
    if order:
        client_text = (
            f"\u274c *Buyurtmangiz rad etildi*\n"
            f"\n"
            f"\U0001f4c4 Buyurtma: *\\#{escape_md(str(order_id))}*\n"
            f"\n"
            f"Afsuski, buyurtmangiz qabul qilinmadi\\.\n"
            f"Batafsil ma'lumot uchun admin bilan bog'laning\\."
        )
        try:
            await bot.send_message(
                order["user_id"], client_text, parse_mode=ParseMode.MARKDOWN_V2
            )
        except Exception:
            pass


# --- Admin: Confirm Payment ---

@admin_router.callback_query(F.data.startswith("admin_paid_"))
async def admin_confirm_payment(callback: CallbackQuery, bot: Bot):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("\u26d4 Sizda ruxsat yo'q", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    await update_order_status(order_id, "in_progress")

    await callback.message.answer(
        f"\u2705 *Buyurtma \\#{escape_md(str(order_id))} \\- to'lov tasdiqlandi*\n\nIsh boshlandi\\!",
        parse_mode=ParseMode.MARKDOWN_V2,
    )
    await callback.answer("\u2705 To'lov tasdiqlandi")

    # Notify client
    order = await get_order_by_id(order_id)
    if order:
        client_text = (
            f"\u2705 *To'lov qabul qilindi\\!*\n"
            f"\n"
            f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\U0001f4c4 Buyurtma: *\\#{escape_md(str(order_id))}*\n"
            f"\n"
            f"\u2699\ufe0f Ishingiz ustida ish boshlandi\\!\n"
            f"Tayyor bo'lgach, sizga xabar beramiz\\."
        )
        try:
            await bot.send_message(
                order["user_id"], client_text, parse_mode=ParseMode.MARKDOWN_V2
            )
        except Exception:
            pass


# --- Admin: Deliver File ---

@admin_router.callback_query(F.data.startswith("admin_deliver_"))
async def admin_deliver_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("\u26d4 Sizda ruxsat yo'q", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    await state.update_data(deliver_order_id=order_id)
    await state.set_state(AdminDeliverState.waiting_file)

    text = (
        f"\U0001f4e4 *Buyurtma \\#{escape_md(str(order_id))} uchun faylni yuboring:*\n"
        f"\n"
        f"Tayyor ishni \\(fayl, rasm, video\\) yuboring\\."
    )
    await callback.message.answer(text, parse_mode=ParseMode.MARKDOWN_V2)
    await callback.answer()


@admin_router.message(AdminDeliverState.waiting_file)
async def admin_deliver_file(message: Message, state: FSMContext, bot: Bot):
    if message.from_user.id not in ADMIN_IDS:
        return

    data = await state.get_data()
    order_id = data["deliver_order_id"]
    await mark_order_completed(order_id)
    await state.clear()

    order = await get_order_by_id(order_id)
    if not order:
        await message.answer("\u26a0\ufe0f Buyurtma topilmadi")
        return

    client_id = order["user_id"]

    # Send congratulations to client
    congrats_text = (
        f"\U0001f389 *Tabriklaymiz\\!*\n"
        f"\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"\n"
        f"\U0001f4c4 Buyurtma \\#{escape_md(str(order_id))} tayyor\\!\n"
        f"\n"
        f"\u2b07\ufe0f Tayyor ishingiz quyida:\n"
    )

    try:
        await bot.send_message(
            client_id, congrats_text, parse_mode=ParseMode.MARKDOWN_V2
        )

        # Forward the file to client
        if message.document:
            await bot.send_document(client_id, message.document.file_id)
        elif message.photo:
            await bot.send_photo(client_id, message.photo[-1].file_id)
        elif message.video:
            await bot.send_video(client_id, message.video.file_id)
        elif message.audio:
            await bot.send_audio(client_id, message.audio.file_id)
        else:
            await bot.copy_message(client_id, message.chat.id, message.message_id)

        thanks_text = (
            f"\n\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
            f"\n"
            f"\U0001f64f *Xizmatimizdan foydalanganingiz uchun\n"
            f"rahmat\\!*\n"
            f"\n"
            f"\u2b50 Agar xizmat yoqqan bo'lsa, do'stlaringizga\n"
            f"ham ulashing\\!"
        )
        await bot.send_message(
            client_id, thanks_text, parse_mode=ParseMode.MARKDOWN_V2
        )
    except Exception:
        pass

    await message.answer(
        f"\u2705 *Buyurtma \\#{escape_md(str(order_id))} \\- fayl yuborildi\\!*\n\nBuyurtma yakunlandi\\.",
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=admin_panel_kb(),
    )
