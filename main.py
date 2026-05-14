from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from datetime import datetime
import pytz
import json
import os

TOKEN = "8543416053:AAH7CBEK9wLfBpY2qGhKkXiqhDcGT_w6SXo"
ADMIN_ID = 7790815629  # ايديك

DB_FILE = "tokens.json"
egypt = pytz.timezone("Africa/Cairo")

# =========================
# STATES
# =========================
(
    NAME, YEAR, MONTH, DAY, HOUR, MINUTE, SECOND, CONFIRM,
    EDIT_NAME, EDIT_YEAR, EDIT_MONTH, EDIT_DAY, EDIT_HOUR, EDIT_MINUTE, EDIT_SECOND, EDIT_CONFIRM,
    DELETE_NAME
) = range(17)

# =========================
# DATA
# =========================
def load_data():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

tokens_data = load_data()

# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اهلا 👋\n\n"
        "/timer اسم\n"
        "/addtoken\n"
        "/edittoken\n"
        "/deletetoken\n"
        "/list"
    )

# =========================
# TIMER
# =========================
async def timer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("اكتب اسم التوكن")

    name = context.args[0].lower()

    if name not in tokens_data:
        return await update.message.reply_text("التوكن غير موجود")

    target = datetime.fromisoformat(tokens_data[name])
    now = datetime.now(egypt)

    if now >= target:
        return await update.message.reply_text(f"تم توزيع توكن {name.upper()} ✅")

    diff = target - now

    days = diff.days
    hours = diff.seconds // 3600
    minutes = (diff.seconds % 3600) // 60
    seconds = diff.seconds % 60

    await update.message.reply_text(
        f"⏳ الوقت المتبقي لتوزيع توكن {name.upper()}:\n"
        f"{days} يوم و {hours} ساعة و {minutes} دقيقة و {seconds} ثانية"
    )

# =========================
# LIST
# =========================
async def list_tokens(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not tokens_data:
        return await update.message.reply_text("مفيش توكنات")

    text = "📌 التوكنات:\n\n"
    for k in tokens_data:
        text += f"- {k.upper()}\n"

    await update.message.reply_text(text)

# =========================
# ADD TOKEN
# =========================
async def addtoken(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    await update.message.reply_text("اسم التوكن:")
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text.lower()
    await update.message.reply_text("السنة:")
    return YEAR

async def get_year(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["year"] = int(update.message.text)
    await update.message.reply_text("الشهر:")
    return MONTH

async def get_month(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["month"] = int(update.message.text)
    await update.message.reply_text("اليوم:")
    return DAY

async def get_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["day"] = int(update.message.text)
    await update.message.reply_text("الساعة:")
    return HOUR

async def get_hour(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["hour"] = int(update.message.text)
    await update.message.reply_text("الدقيقة:")
    return MINUTE

async def get_minute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["minute"] = int(update.message.text)
    await update.message.reply_text("الثانية:")
    return SECOND

async def get_second(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["second"] = int(update.message.text)

    t = context.user_data

    await update.message.reply_text(
        f"راجع:\n"
        f"{t['name']}\n"
        f"{t['year']}-{t['month']}-{t['day']}\n"
        f"{t['hour']}:{t['minute']}:{t['second']}\n\n"
        f"اكتب confirm للتأكيد"
    )

    return CONFIRM

async def confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text.lower() != "confirm":
        return ConversationHandler.END

    t = context.user_data

    target = egypt.localize(datetime(
        t["year"], t["month"], t["day"],
        t["hour"], t["minute"], t["second"]
    ))

    tokens_data[t["name"]] = target.isoformat()
    save_data(tokens_data)

    await update.message.reply_text("تم الإضافة ✅")
    return ConversationHandler.END

# =========================
# EDIT TOKEN
# =========================
async def edittoken(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    await update.message.reply_text("اسم التوكن اللي عايز تعدله:")
    return EDIT_NAME

async def edit_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.lower()

    if name not in tokens_data:
        await update.message.reply_text("مش موجود")
        return ConversationHandler.END

    context.user_data["edit_name"] = name
    await update.message.reply_text("السنة الجديدة:")
    return EDIT_YEAR

async def edit_year(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["year"] = int(update.message.text)
    await update.message.reply_text("الشهر:")
    return EDIT_MONTH

async def edit_month(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["month"] = int(update.message.text)
    await update.message.reply_text("اليوم:")
    return EDIT_DAY

async def edit_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["day"] = int(update.message.text)
    await update.message.reply_text("الساعة:")
    return EDIT_HOUR

async def edit_hour(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["hour"] = int(update.message.text)
    await update.message.reply_text("الدقيقة:")
    return EDIT_MINUTE

async def edit_minute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["minute"] = int(update.message.text)
    await update.message.reply_text("الثانية:")
    return EDIT_SECOND

async def edit_second(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["second"] = int(update.message.text)

    await update.message.reply_text("اكتب confirm للتأكيد")
    return EDIT_CONFIRM

async def edit_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text.lower() != "confirm":
        return ConversationHandler.END

    t = context.user_data

    target = egypt.localize(datetime(
        t["year"], t["month"], t["day"],
        t["hour"], t["minute"], t["second"]
    ))

    tokens_data[t["edit_name"]] = target.isoformat()
    save_data(tokens_data)

    await update.message.reply_text("تم التعديل ✅")
    return ConversationHandler.END

# =========================
# DELETE TOKEN
# =========================
async def deletetoken(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    await update.message.reply_text("اكتب اسم التوكن للحذف:")
    return DELETE_NAME

async def delete_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.lower()

    if name in tokens_data:
        del tokens_data[name]
        save_data(tokens_data)
        await update.message.reply_text("تم الحذف 🗑")
    else:
        await update.message.reply_text("مش موجود")

    return ConversationHandler.END

# =========================
# CANCEL
# =========================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("تم الإلغاء")
    return ConversationHandler.END

# =========================
# MAIN
# =========================
def main():
    app = Application.builder().token(TOKEN).build()

    add_conv = ConversationHandler(
        entry_points=[CommandHandler("addtoken", addtoken)],
        states={
            NAME: [MessageHandler(filters.TEXT, get_name)],
            YEAR: [MessageHandler(filters.TEXT, get_year)],
            MONTH: [MessageHandler(filters.TEXT, get_month)],
            DAY: [MessageHandler(filters.TEXT, get_day)],
            HOUR: [MessageHandler(filters.TEXT, get_hour)],
            MINUTE: [MessageHandler(filters.TEXT, get_minute)],
            SECOND: [MessageHandler(filters.TEXT, get_second)],
            CONFIRM: [MessageHandler(filters.TEXT, confirm)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    edit_conv = ConversationHandler(
        entry_points=[CommandHandler("edittoken", edittoken)],
        states={
            EDIT_NAME: [MessageHandler(filters.TEXT, edit_name)],
            EDIT_YEAR: [MessageHandler(filters.TEXT, edit_year)],
            EDIT_MONTH: [MessageHandler(filters.TEXT, edit_month)],
            EDIT_DAY: [MessageHandler(filters.TEXT, edit_day)],
            EDIT_HOUR: [MessageHandler(filters.TEXT, edit_hour)],
            EDIT_MINUTE: [MessageHandler(filters.TEXT, edit_minute)],
            EDIT_SECOND: [MessageHandler(filters.TEXT, edit_second)],
            EDIT_CONFIRM: [MessageHandler(filters.TEXT, edit_confirm)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    delete_conv = ConversationHandler(
        entry_points=[CommandHandler("deletetoken", deletetoken)],
        states={
            DELETE_NAME: [MessageHandler(filters.TEXT, delete_name)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("timer", timer))
    app.add_handler(CommandHandler("list", list_tokens))

    app.add_handler(add_conv)
    app.add_handler(edit_conv)
    app.add_handler(delete_conv)

    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
