from __future__ import annotations

import telebot

try:
    from src.database import koneksi_database
except ImportError:
    from database import koneksi_database  # type: ignore


def tambah_penyetor(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Menambah penyetor baru.
    Format: /tambah_penyetor <nama>  ATAU  /tambah_penyetor <nama> | <no_hp> | <alamat>
    """
    teks = (message.text or "").replace("/tambah_penyetor", "", 1).strip()
    if not teks:
        bot.reply_to(
            message,
            "Format salah.\nGunakan: `/tambah_penyetor <nama>`\n"
            "Atau lengkap: `/tambah_penyetor <nama> | <no_hp> | <alamat>`",
            parse_mode="Markdown",
        )
        return

    bagian = [b.strip() for b in teks.split("|")]
    nama = bagian[0]
    no_hp = bagian[1] if len(bagian) > 1 and bagian[1] else "-"
    alamat = bagian[2] if len(bagian) > 2 and bagian[2] else "-"

    if not nama:
        bot.reply_to(message, "Nama penyetor tidak boleh kosong.")
        return

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO penyetor (nama, no_hp, alamat) VALUES (?, ?, ?)",
            (nama, no_hp, alamat),
        )
        id_baru = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    bot.reply_to(
        message,
        f"✅ Penyetor *{nama}* berhasil ditambahkan dengan ID: *#{id_baru}*.",
        parse_mode="Markdown",
    )


def lihat_penyetor(bot: telebot.TeleBot, chat_id: int) -> None:
    """Menampilkan semua daftar penyetor beserta panduan perintahnya."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id_penyetor, nama, no_hp FROM penyetor ORDER BY id_penyetor ASC")
        rows = cur.fetchall()
    finally:
        conn.close()

    if not rows:
        teks_daftar = "Belum ada data penyetor terdaftar."
    else:
        baris = [f"• *#{id_p}* — {nama} ({hp or '-'})" for id_p, nama, hp in rows]
        teks_daftar = "👥 *Daftar Penyetor:*\n" + "\n".join(baris)

    bot.send_message(
        chat_id,
        f"{teks_daftar}\n\n"
        "📌 *Kelola Data Penyetor:*\n"
        "• Tambah: `/tambah_penyetor <nama>`\n"
        "• Cari: `/cari_penyetor <nama>`\n"
        "• Ubah: `/ubah_penyetor <id> | <nama> | <no_hp> | <alamat>`\n"
        "• Hapus: `/hapus_penyetor <id>`",
        parse_mode="Markdown",
    )


def cari_penyetor(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Mencari penyetor berdasarkan nama atau ID. Format: /cari_penyetor <kata_kunci>"""
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(message, "Format: `/cari_penyetor <nama_atau_id>`", parse_mode="Markdown")
        return

    kata_kunci = parts[1].strip()
    pola = f"%{kata_kunci}%"
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id_penyetor, nama, no_hp, alamat
            FROM penyetor
            WHERE nama LIKE ? OR CAST(id_penyetor AS TEXT) = ?
            ORDER BY id_penyetor ASC
            """,
            (pola, kata_kunci),
        )
        rows = cur.fetchall()
    finally:
        conn.close()

    if not rows:
        bot.reply_to(message, f"Penyetor dengan kata kunci '{kata_kunci}' tidak ditemukan.")
        return

    baris = [
        f"• *#{id_p}* — {nama} | HP: {hp or '-'} | Alamat: {almt or '-'}"
        for id_p, nama, hp, almt in rows
    ]
    bot.reply_to(message, "🔍 *Hasil Pencarian Penyetor:*\n" + "\n".join(baris), parse_mode="Markdown")


def ubah_penyetor(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Mengubah data penyetor tanpa mengganti ID.
    Format: /ubah_penyetor <id> | <nama_baru> | <no_hp> | <alamat>
    """
    teks = (message.text or "").replace("/ubah_penyetor", "", 1).strip()
    bagian = [b.strip() for b in teks.split("|")]

    if len(bagian) < 2 or not bagian[0].isdigit() or not bagian[1]:
        bot.reply_to(
            message,
            "Format salah.\nGunakan: `/ubah_penyetor <id> | <nama_baru> | <no_hp> | <alamat>`",
            parse_mode="Markdown",
        )
        return

    id_penyetor = int(bagian[0])
    nama_baru = bagian[1]
    no_hp = bagian[2] if len(bagian) > 2 and bagian[2] else "-"
    alamat = bagian[3] if len(bagian) > 3 and bagian[3] else "-"

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE penyetor
            SET nama = ?, no_hp = ?, alamat = ?
            WHERE id_penyetor = ?
            """,
            (nama_baru, no_hp, alamat, id_penyetor),
        )
        conn.commit()
        if cur.rowcount == 0:
            bot.reply_to(message, f"Penyetor #{id_penyetor} tidak ditemukan.")
            return
    finally:
        conn.close()

    bot.reply_to(message, f"✅ Data penyetor *#{id_penyetor}* berhasil diperbarui.", parse_mode="Markdown")


def hapus_penyetor(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Menghapus penyetor hanya jika belum memiliki riwayat transaksi."""
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        bot.reply_to(message, "Format salah. Gunakan: `/hapus_penyetor <id_penyetor>`", parse_mode="Markdown")
        return

    id_penyetor = int(parts[1])
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM setoran WHERE id_penyetor = ? LIMIT 1", (id_penyetor,))
        punya_setoran = cur.fetchone() is not None

        cur.execute("SELECT 1 FROM penarikan WHERE id_penyetor = ? LIMIT 1", (id_penyetor,))
        punya_penarikan = cur.fetchone() is not None

        if punya_setoran or punya_penarikan:
            bot.reply_to(
                message,
                f"❌ Penyetor *#{id_penyetor}* tidak bisa dihapus karena sudah memiliki riwayat transaksi.",
                parse_mode="Markdown",
            )
            return

        cur.execute("DELETE FROM penyetor WHERE id_penyetor = ?", (id_penyetor,))
        conn.commit()
        if cur.rowcount == 0:
            bot.reply_to(message, f"Penyetor #{id_penyetor} tidak ditemukan.")
            return
    finally:
        conn.close()

    bot.reply_to(message, f"✅ Penyetor *#{id_penyetor}* berhasil dihapus.", parse_mode="Markdown")
