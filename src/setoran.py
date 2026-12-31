from __future__ import annotations

from datetime import datetime
import telebot

try:
    from src.database import koneksi_database
    from src.admin import format_rupiah, penyetor_terdaftar, hitung_saldo_penyetor
except ImportError:
    from database import koneksi_database  # type: ignore
    from admin import format_rupiah, penyetor_terdaftar, hitung_saldo_penyetor  # type: ignore


def catat_setoran(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Mencatat setoran rongsok per kg.
    Format: /setor <id_penyetor> <id_kategori> <berat_kg>
    """
    parts = (message.text or "").split()
    if len(parts) != 4:
        bot.reply_to(
            message,
            "Format salah.\nGunakan: `/setor <id_penyetor> <id_kategori> <berat_kg>`\n"
            "Contoh: `/setor 1 1 2.5`",
            parse_mode="Markdown",
        )
        return

    if not parts[1].isdigit() or not parts[2].isdigit():
        bot.reply_to(message, "ID penyetor dan ID kategori harus berupa angka.")
        return

    try:
        id_penyetor = int(parts[1])
        id_kategori = int(parts[2])
        berat_kg = float(parts[3].replace(",", "."))
    except ValueError:
        bot.reply_to(message, "Berat (kg) harus berupa angka (contoh: 2 atau 1,5).")
        return

    if berat_kg <= 0:
        bot.reply_to(message, "Berat setoran harus lebih dari 0 kg.")
        return

    if not penyetor_terdaftar(id_penyetor):
        bot.reply_to(message, f"Penyetor #{id_penyetor} tidak terdaftar.")
        return

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT k.nama_kategori, h.harga_per_kg
            FROM kategori k
            LEFT JOIN harga h ON h.id_harga = (
                SELECT id_harga
                FROM harga
                WHERE id_kategori = k.id_kategori
                ORDER BY id_harga DESC
                LIMIT 1
            )
            WHERE k.id_kategori = ?
            """,
            (id_kategori,),
        )
        row_kat = cur.fetchone()
        if not row_kat:
            bot.reply_to(
                message,
                f"Kategori #{id_kategori} tidak ditemukan. Cek `/harga`.",
                parse_mode="Markdown",
            )
            return

        nama_kategori, harga_per_kg = row_kat
        if harga_per_kg is None:
            bot.reply_to(
                message,
                f"Harga untuk *{nama_kategori}* belum diatur.\n"
                f"Atur dulu dengan: `/ubah_harga {id_kategori} <harga_per_kg>`",
                parse_mode="Markdown",
            )
            return

        total_nilai = int(round(berat_kg * harga_per_kg))
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur.execute(
            """
            INSERT INTO setoran (id_penyetor, id_kategori, berat_kg, total_nilai, status, tanggal)
            VALUES (?, ?, ?, ?, 'TERKONFIRMASI', ?)
            """,
            (id_penyetor, id_kategori, berat_kg, total_nilai, tanggal),
        )
        conn.commit()
    finally:
        conn.close()

    saldo_baru = hitung_saldo_penyetor(id_penyetor)
    bot.reply_to(
        message,
        f"✅ *Setoran Berhasil Dicatat!*\n"
        f"• Penyetor: *#{id_penyetor}*\n"
        f"• Kategori: {nama_kategori} ({format_rupiah(harga_per_kg)}/kg)\n"
        f"• Berat: {berat_kg} kg\n"
        f"• Total Nilai: *{format_rupiah(total_nilai)}*\n"
        f"• Saldo Terkini: *{format_rupiah(saldo_baru)}*",
        parse_mode="Markdown",
    )


def catat_setoran_khusus(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Mencatat setoran Elektronik / Besi dengan harga kesepakatan langsung.
    Format: /setor_khusus <id_penyetor> | <nama_barang> | <harga_total>
    """
    teks = (message.text or "").replace("/setor_khusus", "", 1).strip()
    bagian = [b.strip() for b in teks.split("|")]

    if len(bagian) != 3 or not bagian[0].isdigit():
        bot.reply_to(
            message,
            "Format salah.\nGunakan: `/setor_khusus <id_penyetor> | <nama_barang> | <harga>`\n"
            "Contoh: `/setor_khusus 1 | Besi Tua / Kipas | 15000`",
            parse_mode="Markdown",
        )
        return

    id_penyetor = int(bagian[0])
    nama_barang = bagian[1]
    harga_bersih = bagian[2].replace(".", "").replace(",", "")

    if not nama_barang or not harga_bersih.isdigit() or int(harga_bersih) <= 0:
        bot.reply_to(message, "Nama barang dan harga (> 0) wajib diisi dengan benar.")
        return

    total_nilai = int(harga_bersih)
    if not penyetor_terdaftar(id_penyetor):
        bot.reply_to(message, f"Penyetor #{id_penyetor} tidak terdaftar.")
        return

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO kategori (nama_kategori) VALUES ('Elektronik & Besi')")
        cur.execute("SELECT id_kategori FROM kategori WHERE nama_kategori = 'Elektronik & Besi'")
        id_kategori = cur.fetchone()[0]

        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            """
            INSERT INTO setoran (id_penyetor, id_kategori, berat_kg, total_nilai, status, tanggal)
            VALUES (?, ?, 1, ?, 'TERKONFIRMASI', ?)
            """,
            (id_penyetor, id_kategori, total_nilai, tanggal),
        )
        conn.commit()
    finally:
        conn.close()

    saldo_baru = hitung_saldo_penyetor(id_penyetor)
    bot.reply_to(
        message,
        f"✅ *Setoran Elektronik / Besi Berhasil Dicatat!*\n"
        f"• Penyetor: *#{id_penyetor}*\n"
        f"• Barang: {nama_barang}\n"
        f"• Nilai Disepakati: *{format_rupiah(total_nilai)}*\n"
        f"• Saldo Terkini: *{format_rupiah(saldo_baru)}*",
        parse_mode="Markdown",
    )
