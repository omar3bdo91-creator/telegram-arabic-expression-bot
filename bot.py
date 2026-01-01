import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ===============================
# تخزين حالة المستخدم
# ===============================
USER_STATE = {}

# ===============================
# دالة التقييم حسب سلم التصحيح
# ===============================
def evaluate_expression(text: str, mode: str):
    score = 0
    report = []

    lines = [l for l in text.strip().split("\n") if l.strip()]
    if len(lines) < 2:
        return 0, ["❌ النص قصير جدًا ولا يحقق متطلبات التعبير"]

    title = lines[0]
    body = "\n".join(lines[1:])
    paragraphs = body.split("\n\n")

    # -------------------------------
    # الأفكار – العنوان
    # -------------------------------
    if len(title.split()) >= 2:
        score += 1
        report.append("✔️ العنوان مناسب (+1)")
    else:
        report.append("❌ لا يوجد عنوان مناسب (-1)")

    # -------------------------------
    # الفقرات (مقال)
    # -------------------------------
    if mode == "مقال":
        if len(paragraphs) >= 3:
            score += 3
            report.append("✔️ تقسيم الموضوع إلى ثلاث فقرات (+3)")
        else:
            report.append("❌ عدد الفقرات أقل من المطلوب")

    # -------------------------------
    # علامات الترقيم
    # -------------------------------
    punctuation_count = sum(body.count(p) for p in ["،", ".", "؟", "!"])
    if punctuation_count >= 2:
        score += 2
        report.append("✔️ استخدام علامات ترقيم (+2)")
    else:
        report.append("❌ ضعف في استخدام علامات الترقيم")

    # -------------------------------
    # الأساليب اللغوية
    # -------------------------------
    styles = ["هل", "لماذا", "يا", "ليت", "لو"]
    if any(s in body for s in styles):
        score += 1
        report.append("✔️ توظيف أسلوب لغوي (+1)")

    # -------------------------------
    # الصور البيانية
    # -------------------------------
    metaphors = ["كأن", "مثل", "كـ"]
    if any(m in body for m in metaphors):
        score += 1
        report.append("✔️ توظيف صورة بيانية (+1)")

    # -------------------------------
    # ضبط العلامة النهائية
    # -------------------------------
    if score > 15:
        score = 15

    return score, report


# ===============================
# أوامر البوت
# ===============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["✍️ مقال", "📔 يوميات"]]
    await update.message.reply_text(
        "مرحبًا 👋\nاختر نوع التعبير:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=True
        )
    )

async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "✍️ مقال":
        USER_STATE[update.effective_user.id] = "مقال"
    elif text == "📔 يوميات":
        USER_STATE[update.effective_user.id] = "يوميات"
    else:
        return

    await update.message.reply_text("📩 أرسل نص التعبير الآن")

async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in USER_STATE:
        await update.message.reply_text("يرجى اختيار نوع التعبير أولًا باستخدام /start")
        return

    mode = USER_STATE[user_id]
    text = update.message.text

    score, report = evaluate_expression(text, mode)

    response = f"📌 نوع التعبير: {mode}\n\n"
    response += "\n".join(report)
    response += f"\n\n🟢 العلامة النهائية: {score} / 15"

    await update.message.reply_text(response)
    del USER_STATE[user_id]


# ===============================
# تشغيل البوت
# ===============================
def main():
    TOKEN = os.getenv("BOT_TOKEN")
    if not TOKEN:
        raise ValueError("BOT_TOKEN غير موجود")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Regex("^(✍️ مقال|📔 يوميات)$"), choose_type))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text))

    app.run_polling()


if __name__ == "__main__":
    main()
