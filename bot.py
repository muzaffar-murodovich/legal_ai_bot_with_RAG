import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import rag
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)

DISCLAIMER = (
    "\n\n_Eslatma: bu bot faqat Konstitutsiya matnini tushuntiradi va "
    "rasmiy huquqiy maslahat bermaydi. Aniq holatlar uchun yuristga murojaat qiling._"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum! Men O'zbekiston Konstitutsiyasi bo'yicha savollaringizga "
        "javob beraman. Savolingizni yozing."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text
    # "Yozmoqda..." ko'rsatkichi
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        result = rag.query(question)  # <-- to'g'ridan-to'g'ri chaqiruv, HTTP yo'q
        text = result["answer"] + DISCLAIMER
        await update.message.reply_text(text, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Xato: {e}")
        await update.message.reply_text("Kechirasiz, xatolik yuz berdi. Qayta urinib ko'ring.")

def main():
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()