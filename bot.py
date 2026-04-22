import os

import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, Update, WebAppInfo
from telegram.ext import ApplicationBuilder, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

from config import API_URL, WEBAPP_URL

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API = API_URL
DEFAULT_MODE = "analyze"


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Open IDE", web_app=WebAppInfo(url=WEBAPP_URL))],
        [
            InlineKeyboardButton("Analyze", callback_data="mode:analyze"),
            InlineKeyboardButton("Fix", callback_data="mode:fix"),
            InlineKeyboardButton("Run", callback_data="mode:run"),
        ],
    ])


def chat_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            ["Analyze", "Fix", "Run"],
            [KeyboardButton("Open IDE", web_app=WebAppInfo(url=WEBAPP_URL)), "/start"],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


def mode_title(mode: str) -> str:
    titles = {
        "analyze": "Analyze",
        "fix": "Fix",
        "run": "Run",
    }
    return titles.get(mode, "Analyze")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = DEFAULT_MODE

    await update.message.reply_text(
        "SaaS Ready\n\n"
        "Default mode: Analyze.\n"
        "Send code as a message or choose a mode below.",
        reply_markup=main_keyboard(),
    )
    await update.message.reply_text(
        "The bottom menu is active too.",
        reply_markup=chat_keyboard(),
    )


async def set_mode(update: Update, context: ContextTypes.DEFAULT_TYPE, mode: str):
    context.user_data["mode"] = mode
    await update.effective_message.reply_text(
        f"Mode changed: {mode_title(mode)}\n\nNow send your code.",
        reply_markup=chat_keyboard(),
    )


async def analyze_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_mode(update, context, "analyze")


async def fix_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_mode(update, context, "fix")


async def run_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_mode(update, context, "run")


async def on_mode_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    _, mode = query.data.split(":", 1)
    context.user_data["mode"] = mode

    await query.edit_message_text(
        "SaaS Ready\n\n"
        f"Active mode: {mode_title(mode)}\n"
        "Send code as a message or open the IDE.",
        reply_markup=main_keyboard(),
    )


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "Analyze":
        await set_mode(update, context, "analyze")
        return

    if text == "Fix":
        await set_mode(update, context, "fix")
        return

    if text == "Run":
        await set_mode(update, context, "run")
        return

    mode = context.user_data.get("mode", DEFAULT_MODE)

    try:
        response = requests.post(
            f"{API}/{mode}",
            json={
                "code": text,
                "user_id": str(update.message.chat_id),
            },
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        answer = data.get("ai") or data.get("output") or "no response"
    except requests.RequestException:
        answer = (
            "Server is unavailable right now.\n\n"
            "Check that backend and ngrok are running, then try again."
        )

    await update.message.reply_text(answer, reply_markup=chat_keyboard())


if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("analyze", analyze_mode))
app.add_handler(CommandHandler("fix", fix_mode))
app.add_handler(CommandHandler("run", run_mode))
app.add_handler(CallbackQueryHandler(on_mode_click, pattern=r"^mode:"))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()
