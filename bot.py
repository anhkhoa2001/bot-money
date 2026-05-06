import logging
import os
from collections import defaultdict
from datetime import datetime

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

from categorizer import categorize
from database import clear_monthly_expenses, get_monthly_expenses, init_db, insert_expense
from parser import parse_expense_message

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.environ.get("DATABASE_PATH", "expense.db")

HELP_MESSAGE = (
    "🤖 *Bot Ghi Chép Chi Tiêu*\n\n"
    "📝 *Cách sử dụng:*\n"
    "Nhắn tin theo cú pháp: `[số tiền] [nội dung]`\n\n"
    "💡 *Ví dụ:*\n"
    "• `100k cafe`\n"
    "• `50000 xăng`\n"
    "• `200K bánh mì`\n\n"
    "📊 *Lệnh khác:*\n"
    "/thongke — Xem thống kê tháng này\n"
    "/clear — Xoá hết chi tiêu tháng này\n"
    "/help — Hướng dẫn đầy đủ\n\n"
    "⚠️ *Lưu ý:*\n"
    "• Số tiền tối thiểu: 1,000đ\n"
    "• Hỗ trợ hậu tố `k`/`K` (nhân 1,000)"
)


async def start_handler(update: Update, context) -> None:
    await update.message.reply_text(HELP_MESSAGE, parse_mode="Markdown")


async def help_handler(update: Update, context) -> None:
    await update.message.reply_text(HELP_MESSAGE, parse_mode="Markdown")


async def thongke_handler(update: Update, context) -> None:
    user_id = str(update.effective_user.id)
    now = datetime.now()
    year = now.year
    month = now.month

    try:
        expenses = get_monthly_expenses(DB_PATH, user_id, year, month)
    except Exception as e:
        logger.error("DB error in thongke: %s", e)
        await update.message.reply_text("❌ Lỗi hệ thống, thử lại sau")
        return

    if not expenses:
        await update.message.reply_text("📊 Tháng này chưa có chi tiêu nào.")
        return

    category_totals: dict[str, int] = defaultdict(int)
    category_items: dict[str, list[tuple[str, int]]] = defaultdict(list)

    for exp in expenses:
        category_totals[exp["category"]] += exp["amount"]
        category_items[exp["category"]].append((exp["description"], exp["amount"]))

    category_emoji = {
        "AI & Công nghệ": "🤖",
        "Ăn uống": "🍔",
        "Di chuyển": "⛽",
        "Mua sắm": "🛍️",
        "Giải trí": "🎮",
        "Bills": "📄",
        "Sức khỏe": "💊",
        "Khác": "📦",
    }

    lines = [f"📊 *Thống kê tháng {month}/{year}*\n"]
    total = 0

    for category, total_amount in category_totals.items():
        emoji = category_emoji.get(category, "📦")
        lines.append(f"{emoji} *{category}*: {total_amount:,}đ")
        for desc, amount in category_items[category]:
            lines.append(f"  • {desc} - {amount:,}đ")
        lines.append("")
        total += total_amount

    lines.append("────────────────")
    lines.append(f"💰 *Tổng: {total:,}đ*")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def clear_handler(update: Update, context) -> None:
    user_id = str(update.effective_user.id)
    now = datetime.now()
    year = now.year
    month = now.month

    try:
        deleted = clear_monthly_expenses(DB_PATH, user_id, year, month)
    except Exception as e:
        logger.error("DB error in clear: %s", e)
        await update.message.reply_text("❌ Lỗi hệ thống, thử lại sau")
        return

    if deleted == 0:
        await update.message.reply_text("📊 Tháng này chưa có chi tiêu nào.")
        return

    await update.message.reply_text(f"🗑️ Đã xoá {deleted} khoản chi tiêu tháng {month}/{year}.")


async def text_handler(update: Update, context) -> None:
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    user_id = str(update.effective_user.id)

    logger.info("Received message from user %s: %s", user_id, text)

    parsed = parse_expense_message(text)

    if parsed is None:
        await update.message.reply_text("❌ Format không hợp lệ. Ví dụ: `100k cafe`", parse_mode="Markdown")
        return

    amount, description = parsed
    category = categorize(description)

    try:
        expense_id = insert_expense(DB_PATH, user_id, amount, description, category)
        logger.info("Saved expense id=%d: %dđ - %s (%s)", expense_id, amount, description, category)
    except Exception as e:
        logger.error("DB error inserting expense: %s", e)
        await update.message.reply_text("❌ Lỗi hệ thống, thử lại sau")
        return

    reply = f"✅ Đã ghi: {amount:,}đ - {description} ({category})"
    await update.message.reply_text(reply)


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN environment variable is required")

    init_db(DB_PATH)
    logger.info("Database initialized")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))
    app.add_handler(CommandHandler("thongke", thongke_handler))
    app.add_handler(CommandHandler("clear", clear_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    logger.info("Bot is ready")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()