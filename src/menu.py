from telebot import types

def menu_utama():
    """
    Menampilkan tombol menu utama Rongsok Care Bot.
    """
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("👥 Data Penyetor", callback_data="data_penyetor"),
        types.InlineKeyboardButton("♻️ Catat Setoran", callback_data="catat_setoran"),
        types.InlineKeyboardButton("📋 Riwayat Setoran", callback_data="riwayat_setoran"),
        types.InlineKeyboardButton("💰 Informasi Tabungan", callback_data="informasi_tabungan"),
        types.InlineKeyboardButton("🏷️ Daftar Harga", callback_data="daftar_harga"),
        types.InlineKeyboardButton("❓ Bantuan", callback_data="bantuan")
    )
    return markup

