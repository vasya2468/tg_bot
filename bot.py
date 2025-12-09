from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import os

TOKEN = "8269738003:AAEek0iztlLOiBk6uFgBVUN666zdKh3L6PU"
OWNER_ID = 1532005094  # замени на свой ID


# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [KeyboardButton("📝 Оставить заявку")],
        [KeyboardButton("ℹ Информация")],
        [KeyboardButton("📂 Мои заявки")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "Привет! Это демо-бот.\nМожешь оставить заявку или посмотреть информацию.",
        reply_markup=reply_markup
    )


# Общий обработчик
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user

    # --- Оставить заявку ---
    if text == "📝 Оставить заявку":
        context.user_data["waiting_for_lead"] = True
        await update.message.reply_text(
            "Ок, напиши имя и номер.\nНапример: Иван, +79991234567"
        )
        return

    # --- Информация ---
    if text == "ℹ Информация":
        await update.message.reply_text(
            "Здесь может быть информация о бизнесе."
        )
        return

    # --- Мои заявки ---
    if text == "📂 Мои заявки":
        if user.id != OWNER_ID:
            await update.message.reply_text("Эта функция только для владельца.")
            return

        if not os.path.exists("leads.txt"):
            await update.message.reply_text("Заявок пока нет.")
            return

        with open("leads.txt", "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            await update.message.reply_text("Заявок пока нет.")
            return

        last_lines = lines[-10:]
        text_block = "📂 Последние заявки:\n\n" + "".join(last_lines)

        if len(text_block) > 4000:
            text_block = text_block[-4000:]

        await update.message.reply_text(text_block)
        return

    # --- Обработка заявки ---
    if context.user_data.get("waiting_for_lead"):
        context.user_data["waiting_for_lead"] = False
        lead_text = text

        from datetime import datetime
        line = (
            f"{datetime.now().isoformat()} | "
            f"id={user.id} | username=@{user.username} | "
            f"data={lead_text}\n"
        )

        # запись в файл
        with open("leads.txt", "a", encoding="utf-8") as f:
            f.write(line)

        # уведомление владельцу
        notify = (
            "📩 Новая заявка из бота\n\n"
            f"Текст: {lead_text}\n"
            f"id: {user.id}\n"
            f"username: @{user.username}"
        )

        try:
            await context.bot.send_message(chat_id=OWNER_ID, text=notify)
        except Exception as e:
            print("Ошибка отправки уведомления:", e)

        await update.message.reply_text("Спасибо! Заявка сохранена.")
        return

    # --- Эхо ---
    await update.message.reply_text(f"Ты написал: {text}")


# Запуск
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Бот запущен. Нажми Ctrl+C, чтобы остановить.")
    app.run_polling()


if __name__ == "__main__":
    main()
