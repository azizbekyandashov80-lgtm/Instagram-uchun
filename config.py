import os
import logging

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

ADMIN_IDS = [
    int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()
]
if not ADMIN_IDS:
    logging.warning("ADMIN_IDS is not set or empty. No users will have admin access.")

# Payment details
PAYMENT_CARD = os.getenv("PAYMENT_CARD", "8600 0000 0000 0000")
PAYMENT_INFO = "Click/Payme orqali"

# Order statuses
STATUS_NEW = "new"
STATUS_PENDING_PAYMENT = "pending_payment"
STATUS_IN_PROGRESS = "in_progress"
STATUS_COMPLETED = "completed"
STATUS_CANCELLED = "cancelled"

STATUS_LABELS = {
    STATUS_NEW: "\u2728 Yangi",
    STATUS_PENDING_PAYMENT: "\U0001f4b3 To'lov kutilmoqda",
    STATUS_IN_PROGRESS: "\u2699\ufe0f Jarayonda",
    STATUS_COMPLETED: "\u2705 Bajarildi",
    STATUS_CANCELLED: "\u274c Bekor qilingan",
}
