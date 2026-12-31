import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from src.menu import menu_utama

# Memuat token dari file .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

# Fungsi untuk merespons perintah /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo! \n Selamat datang di Rongsok Care Bot PKK RT 02 RW 13. 👋\n"
        "Sistem siap digunakan.",
        reply_markup=menu_utama()
    )

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    
    print("Bot sedang berjalan... Tekan Ctrl+C untuk berhenti.")
    app.run_polling()
