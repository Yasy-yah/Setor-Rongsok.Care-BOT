from __future__ import annotations

import os
from datetime import datetime
from typing import Iterable

import telebot

try:
    from src.database import koneksi_database
except ImportError:
    from database import koneksi_database  # type: ignore


def get_admin_ids() -> set[int]:
    """Ambil daftar Telegram user_id admin dari environment (ADMIN_IDS=123,456)."""
    raw = os.getenv("ADMIN_IDS", "")
    result: set[int] = set()
    for item in raw.split(","):
        item = item.strip()
        if item.isdigit():
            result.add(int(item))
    return result


def is_admin(user_id: int | None, admin_ids: Iterable[int] | None = None) -> bool:
    """Periksa hak akses admin menggunakan ID Telegram."""
    if user_id is None:
        return False
    allowed = set(admin_ids) if admin_ids is not None else get_admin_ids()
    return user_id in allowed


def format_rupiah(nominal: int | float) -> str:
    """Format nominal angka ke format Rupiah Indonesia."""
    return f"Rp{int(nominal):,}".replace(",", ".")


def penyetor_terdaftar(id_penyetor: int) -> bool:
    """Pastikan ID penyetor memang terdaftar di tabel penyetor."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM penyetor WHERE id_penyetor = ? LIMIT 1",
            (id_penyetor,),
        )
        return cur.fetchone() is not None
    finally:
        conn.close()


def hitung_saldo_penyetor(id_penyetor: int) -> int:
    """
    Hitung saldo berbasis transaksi tercatat:
    Saldo = Saldo Awal + Setoran Terkonfirmasi - Penarikan
    """
    conn = koneksi_database()
    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT COALESCE(SUM(jumlah), 0) FROM saldo_awal WHERE id_penyetor = ?",
            (id_penyetor,),
        )
        saldo_awal = cur.fetchone()[0]

        cur.execute(
            """
            SELECT COALESCE(SUM(total_nilai), 0)
            FROM setoran
            WHERE id_penyetor = ? AND status = 'TERKONFIRMASI'
            """,
            (id_penyetor,),
        )
        total_setoran = cur.fetchone()[0]

        cur.execute(
            "SELECT COALESCE(SUM(jumlah), 0) FROM penarikan WHERE id_penyetor = ?",
            (id_penyetor,),
        )
        total_penarikan = cur.fetchone()[0]

        return int(saldo_awal + total_setoran - total_penarikan)
    finally:
        conn.close()


def input_saldo_awal_dari_sheets(rows: list[tuple[int, int, str]]) -> int:
    """
    Input saldo awal terverifikasi dari Google Sheets: (id_penyetor, jumlah, sumber_ref).
    Koordinasikan nama kolom (keterangan/sumber_ref & tanggal) dengan database.py.
    """
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        inserted = 0
        for id_penyetor, jumlah, sumber_ref in rows:
            cur.execute(
                """
                INSERT INTO saldo_awal (id_penyetor, jumlah, keterangan, tanggal)
                VALUES (?, ?, ?, ?)
                """,
                (id_penyetor, int(jumlah), sumber_ref, tanggal),
            )
            inserted += 1
        conn.commit()
        return inserted
    finally:
        conn.close()


def lihat_harga(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Tampilkan daftar harga aktif terbaru per kategori rongsok."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()

        # Isi kategori dasar otomatis jika tabel masih kosong
        cur.execute("SELECT COUNT(*) FROM kategori")
        if cur.fetchone()[0] == 0:
            kategori_awal = ["Plastik", "Botol Plastik", "Kardus", "Dupleks", "Barang elektronik", "Atom","Kertas", "Besi"]
            for nama_kat in kategori_awal:
                cur.execute(
                    "INSERT OR IGNORE INTO kategori (nama_kategori) VALUES (?)",
                    (nama_kat,),
                )
            conn.commit()

        cur.execute(
            """
            SELECT k.id_kategori, k.nama_kategori, h.harga_per_kg
            FROM kategori k
            LEFT JOIN harga h ON h.id_harga = (
                SELECT id_harga
                FROM harga
                WHERE id_kategori = k.id_kategori
                ORDER BY id_harga DESC
                LIMIT 1
            )
            ORDER BY k.id_kategori ASC
            """
        )
        rows = cur.fetchall()
    finally:
        conn.close()

    if not rows:
        bot.reply_to(message, "Belum ada data kategori atau harga.")
        return

    lines = ["Daftar Harga Kategori Rongsok:"]
    for id_kat, nama, harga in rows:
        label = f"{format_rupiah(harga)}/kg" if harga is not None else "Belum diatur"
        lines.append(f"{id_kat}. {nama} — {label}")
    bot.reply_to(message, "\n".join(lines))

def kelola_harga(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Simpan harga baru untuk transaksi berikutnya (riwayat tersimpan).
    PENTING: Jangan mengubah total_nilai pada setoran lama.
    Format: /ubah_harga <id_kategori> <harga_per_kg>
    """
    user_id = message.from_user.id if message.from_user else None
    if not is_admin(user_id):
        bot.reply_to(message, "Akses ditolak. Fitur ini khusus admin.")
        return

    parts = (message.text or "").split()
    if len(parts) != 3:
        bot.reply_to(message, "Format: /ubah_harga <id_kategori> <harga_per_kg>")
        return

    try:
        id_kategori = int(parts[1])
        harga_baru = int(parts[2].replace(".","").replace(",",""))
    except ValueError:
        bot.reply_to(message, "ID kategori dan harga harus berupa angka bulat.")
        return

    if harga_baru <= 0:
        bot.reply_to(message, "Harga per kg harus lebih dari 0.")
        return

    tanggal_berlaku = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO harga (id_kategori, harga_per_kg, tanggal_berlaku)
            VALUES (?, ?, ?)
            """,
            (id_kategori, harga_baru, tanggal_berlaku),
        )
        conn.commit()
    finally:
        conn.close()

    bot.reply_to(
        message,
        f"Harga kategori #{id_kategori} diperbarui menjadi {format_rupiah(harga_baru)}/kg "
        "untuk transaksi berikutnya (setoran lama tidak berubah).",
    )

def tambah_kategori(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Menambahkan kategori rongsok baru. Format: /tambah_kategori <nama_kategori>"""
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(
            message,
            "Format salah. Gunakan: `/tambah_kategori <nama_kategori>`",
            parse_mode="Markdown",
        )
        return

    nama_kategori = parts[1].strip().title()
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO kategori (nama_kategori) VALUES (?)",
            (nama_kategori,),
        )
        if cur.rowcount == 0:
            bot.reply_to(message, f"Kategori '{nama_kategori}' sudah ada di daftar.")
            return
        id_baru = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    bot.reply_to(
        message,
        f"✅ Kategori *{nama_kategori}* berhasil ditambahkan dengan ID: *#{id_baru}*.\n"
        f"Atur harganya dengan: `/ubah_harga {id_baru} <harga_per_kg>`",
        parse_mode="Markdown",
    )

def lihat_tabungan(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Lihat saldo penyetor berdasarkan ID penyetor. Format: /saldo <id_penyetor>"""
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        bot.reply_to(message, "Format: /saldo <id_penyetor>")
        return

    id_penyetor = int(parts[1])
    if not penyetor_terdaftar(id_penyetor):
        bot.reply_to(message, f"Penyetor #{id_penyetor} tidak terdaftar.")
        return

    saldo = hitung_saldo_penyetor(id_penyetor)
    bot.reply_to(message, f"Saldo penyetor #{id_penyetor}: {format_rupiah(saldo)}")


def riwayat_tabungan(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Tampilkan saldo awal, setoran terkonfirmasi, dan penarikan. Format: /riwayat <id_penyetor>"""
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        bot.reply_to(message, "Format: /riwayat <id_penyetor>")
        return

    id_penyetor = int(parts[1])
    if not penyetor_terdaftar(id_penyetor):
        bot.reply_to(message, f"Penyetor #{id_penyetor} tidak terdaftar.")
        return

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT 'SALDO_AWAL', jumlah, COALESCE(tanggal, '-')
            FROM saldo_awal WHERE id_penyetor = ?
            UNION ALL
            SELECT 'SETORAN', total_nilai, COALESCE(tanggal, '-')
            FROM setoran WHERE id_penyetor = ? AND status = 'TERKONFIRMASI'
            UNION ALL
            SELECT 'PENARIKAN', -jumlah, COALESCE(tanggal, '-')
            FROM penarikan WHERE id_penyetor = ?
            ORDER BY 3 DESC
            LIMIT 20
            """,
            (id_penyetor, id_penyetor, id_penyetor),
        )
        rows = cur.fetchall()
    finally:
        conn.close()

    if not rows:
        bot.reply_to(message, f"Belum ada riwayat untuk penyetor #{id_penyetor}.")
        return

    lines = [f"Riwayat Tabungan Penyetor #{id_penyetor}:"]
    for jenis, nominal, tgl in rows:
        tanda = "+" if nominal >= 0 else "-"
        lines.append(f"- [{tgl}] {jenis}: {tanda}{format_rupiah(abs(nominal))}")
    bot.reply_to(message, "\n".join(lines))


def catat_penarikan(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """
    Catat penarikan tabungan setelah memastikan saldo mencukupi.
    Menyimpan ID admin dan tanggal penarikan.
    Format: /tarik <id_penyetor> <jumlah>
    """
    admin_id = message.from_user.id if message.from_user else None
    if not is_admin(admin_id):
        bot.reply_to(message, "Akses ditolak. Fitur ini khusus admin.")
        return

    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        bot.reply_to(message, "Format: /tarik <id_penyetor> <jumlah>")
        return

    id_penyetor = int(parts[1])
    jumlah = int(parts[2])
    if not penyetor_terdaftar(id_penyetor):
        bot.reply_to(message, f"Penyetor #{id_penyetor} tidak terdaftar.")
        return

    saldo_sekarang = hitung_saldo_penyetor(id_penyetor)
    if jumlah <= 0 or jumlah > saldo_sekarang:
        bot.reply_to(
            message,
            f"Penarikan ditolak. Saldo tersedia: {format_rupiah(saldo_sekarang)}.",
        )
        return

    tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO penarikan (id_penyetor, jumlah, id_admin, tanggal)
            VALUES (?, ?, ?, ?)
            """,
            (id_penyetor, jumlah, admin_id, tanggal),
        )
        conn.commit()
    finally:
        conn.close()

    saldo_baru = hitung_saldo_penyetor(id_penyetor)
    bot.reply_to(
        message,
        f"Penarikan {format_rupiah(jumlah)} dicatat. Sisa saldo: {format_rupiah(saldo_baru)}",
    )


def laporan_rekap(bot: telebot.TeleBot, message: telebot.types.Message) -> None:
    """Ringkasan total setoran, total penarikan, dan saldo masing-masing penyetor."""
    admin_id = message.from_user.id if message.from_user else None
    if not is_admin(admin_id):
        bot.reply_to(message, "Akses ditolak. Fitur ini khusus admin.")
        return

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id_penyetor, nama FROM penyetor ORDER BY id_penyetor ASC")
        penyetor_rows = cur.fetchall()

        cur.execute(
            "SELECT COALESCE(SUM(total_nilai), 0) FROM setoran WHERE status = 'TERKONFIRMASI'"
        )
        total_setoran = int(cur.fetchone()[0])

        cur.execute("SELECT COALESCE(SUM(jumlah), 0) FROM penarikan")
        total_penarikan = int(cur.fetchone()[0])
    finally:
        conn.close()

    lines = [
        "Laporan Setoran & Tabungan",
        f"Total Setoran Terkonfirmasi: {format_rupiah(total_setoran)}",
        f"Total Penarikan: {format_rupiah(total_penarikan)}",
        "",
        "Saldo per Penyetor:",
    ]
    for id_p, nama in penyetor_rows:
        lines.append(f"- #{id_p} {nama}: {format_rupiah(hitung_saldo_penyetor(id_p))}")
    bot.reply_to(message, "\n".join(lines))