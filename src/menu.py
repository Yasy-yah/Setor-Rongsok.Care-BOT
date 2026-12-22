from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def menu_utama():
    """
    Menampilkan tombol menu utama Rongsok Care Bot.
    """

    keyboard = [
        [
            InlineKeyboardButton(
                "👥 Data Penyetor",
                callback_data="data_penyetor"
            )
        ],
        [
            InlineKeyboardButton(
                "♻️ Catat Setoran",
                callback_data="catat_setoran"
            )
        ],
        [
            InlineKeyboardButton(
                "📋 Riwayat Setoran",
                callback_data="riwayat_setoran"
            )
        ],
        [
            InlineKeyboardButton(
                "💰 Informasi Tabungan",
                callback_data="informasi_tabungan"
            )
        ],
        [
            InlineKeyboardButton(
                "❓ Bantuan",
                callback_data="bantuan"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)


def menu_admin():
    """
    Menampilkan tombol menu khusus admin atau petugas.
    """

    keyboard = [
        [
            InlineKeyboardButton(
                "👥 Kelola Data Penyetor",
                callback_data="data_penyetor"
            )
        ],
        [
            InlineKeyboardButton(
                "♻️ Catat Setoran",
                callback_data="catat_setoran"
            )
        ],
        [
            InlineKeyboardButton(
                "💸 Catat Penarikan",
                callback_data="catat_penarikan"
            )
        ],
        [
            InlineKeyboardButton(
                "🏷️ Kelola Harga Rongsok",
                callback_data="kelola_harga"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 Laporan Tabungan",
                callback_data="laporan_tabungan"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Kembali",
                callback_data="menu_utama"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)
