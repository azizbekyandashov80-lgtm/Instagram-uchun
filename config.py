import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

ADMIN_IDS = [
    int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()
] or [123456789]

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
