import os
import telebot
from dotenv import load_dotenv
from database import init_db
from menu import menu_utama
from admin import (
    lihat_harga,
    kelola_harga,
    lihat_tabungan,
    riwayat_tabungan,
    catat_penarikan,
    laporan_rekap,
    tambah_kategori,
)
from penyetor import (
    tambah_penyetor,
    hapus_penyetor,
    lihat_penyetor,
    cari_penyetor,
    ubah_penyetor,
)
from setoran import (
    catat_setoran,
    catat_setoran_khusus,
)

# Memuat token dari file .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

init_db()

# Inisialisasi bot
bot = telebot.TeleBot(TOKEN)

# Fungsi untuk merespons perintah /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(
        message.chat.id,
        "Halo!\nSelamat datang di Rongsok Care Bot PKK RT 02 RW 13. 👋\n"
        "Sistem siap digunakan.",
        reply_markup=menu_utama()
    )

@bot.message_handler(commands=["harga"])
def handle_harga(message):
    lihat_harga(bot, message)

@bot.message_handler(commands=["ubah_harga"])
def handle_ubah_harga(message):
    kelola_harga(bot, message)


@bot.message_handler(commands=["saldo"])
def handle_saldo(message):
    lihat_tabungan(bot, message)


@bot.message_handler(commands=["riwayat"])
def handle_riwayat(message):
    riwayat_tabungan(bot, message)


@bot.message_handler(commands=["tarik"])
def handle_tarik(message):
    catat_penarikan(bot, message)


@bot.message_handler(commands=["laporan"])
def handle_laporan(message):
    laporan_rekap(bot, message)

@bot.message_handler(commands=["tambah_penyetor"])
def handle_tambah_penyetor(message):    
    tambah_penyetor(bot, message)

@bot.message_handler(commands=["hapus_penyetor"])
def handle_hapus_penyetor(message):
    hapus_penyetor(bot, message)

@bot.message_handler(commands=["tambah_kategori"])
def handle_tambah_kategori(message):
    tambah_kategori(bot, message)

@bot.message_handler(commands=["setor"])
def handle_setor(message):
    catat_setoran(bot, message)

@bot.message_handler(commands=["setor_khusus"])
def handle_setor_khusus(message):
    catat_setoran_khusus(bot, message)

@bot.message_handler(commands=["cari_penyetor"])
def handle_cari_penyetor(message):
    cari_penyetor(bot, message)

@bot.message_handler(commands=["ubah_penyetor"])
def handle_ubah_penyetor(message):
    ubah_penyetor(bot, message)

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id

    if call.data == "informasi_tabungan":
        bot.send_message(
            chat_id,
            "Untuk cek saldo, ketik:\n`/saldo <id_penyetor>`\n\n"
            "Untuk cek riwayat, ketik:\n`/riwayat <id_penyetor>`",
            parse_mode="Markdown",
        )

    elif call.data == "riwayat_setoran":
        bot.send_message(
            chat_id,
            "Ketik perintah berikut untuk melihat riwayat:\n`/riwayat <id_penyetor>`",
            parse_mode="Markdown",
        )

    elif call.data == "data_penyetor":
        lihat_penyetor(bot, chat_id)

    elif call.data == "catat_setoran":
        bot.send_message(
            chat_id,
            "♻️ *Catat Setoran Rongsok:*\n"
            "• Rongsok Kiloan:\n`/setor <id_penyetor> <id_kategori> <berat_kg>`\n"
            "• Elektronik & Besi (Harga Langsung):\n`/setor_khusus <id_penyetor> | <nama_barang> | <harga>`\n\n"
            "Contoh Kiloan: `/setor 1 1 2.5`\n"
            "Contoh Khusus: `/setor_khusus 1 | Besi Tua / Kipas | 15000`\n\n"
            "_(Cek ID penyetor di menu Data Penyetor & ID kategori di `/harga`)_",
            parse_mode="Markdown",
        )

    elif call.data == "catat_setoran_khusus":
        bot.send_message(
            chat_id,
            "♻️ *Catat Setoran Rongsok Khusus:*\n"
            "Gunakan format: `/setor_khusus <id_penyetor> <id_kategori> <berat_kg>`\n"
            "Contoh: `/setor_khusus 1 1 2.5`\n\n"
            "_(Cek ID penyetor di menu Data Penyetor & ID kategori di `/harga`)_",
            parse_mode="Markdown",
        )

    elif call.data == "bantuan":
        bot.send_message(
            chat_id,
            "📌 *Daftar Perintah Bantuan:*\n"
            "/tambah\\_penyetor `<nama>` - Tambah penyetor baru\n"
            "/cari\\_penyetor `<nama>` - Cari data penyetor\n"
            "/ubah\\_penyetor `<id> | <nama> | <hp> | <alamat>` - Ubah penyetor\n"
            "/hapus\\_penyetor `<id>` - Hapus penyetor\n"
            "/setor `<id_penyetor> <id_kategori> <berat>` - Setor rongsok kiloan\n"
            "/setor\\_khusus `<id> | <barang> | <harga>` - Setor elektronik/besi\n"
            "/harga - Lihat daftar harga rongsok\n"
            "/ubah\\_harga `<id_kategori> <harga>` - Ubah harga\n"
            "/tambah\\_kategori `<nama>` - Tambah kategori baru\n"
            "/saldo `<id>` - Cek saldo tabungan\n"
            "/riwayat `<id>` - Cek riwayat transaksi\n"
            "/tarik `<id>` `<jumlah>` - Catat penarikan\n"
            "/laporan - Lihat laporan rekap",
            parse_mode="Markdown",
        )

    else:
        bot.send_message(chat_id, f"Menu `{call.data}` sedang dalam pengembangan.")


if __name__ == "__main__":
    print("Bot sedang berjalan... Tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling()