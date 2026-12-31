<<<<<<< HEAD
import os
import sqlite3

# Lokasi file database di dalam folder project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "rongsok_care.db")


def koneksi_database():
    """Membuat dan mengembalikan koneksi ke database SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def delete_penyetor(id_penyetor: int) -> bool:
    """Menghapus penyetor berdasarkan ID. Mengembalikan True jika berhasil."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        # Hapus riwayat transaksi terkait agar tidak terkena error FOREIGN KEY
        cur.execute("DELETE FROM saldo_awal WHERE id_penyetor = ?", (id_penyetor,))
        cur.execute("DELETE FROM setoran WHERE id_penyetor = ?", (id_penyetor,))
        cur.execute("DELETE FROM penarikan WHERE id_penyetor = ?", (id_penyetor,))
        
        # Hapus data penyetor utama
        cur.execute("DELETE FROM penyetor WHERE id_penyetor = ?", (id_penyetor,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()

def add_penyetor(nama: str, no_hp: str = "-", alamat: str = "-") -> int:
    """Menyimpan data penyetor baru ke tabel penyetor dan mengembalikan ID-nya."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO penyetor (nama, no_hp, alamat) VALUES (?, ?, ?)",
            (nama, no_hp, alamat),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def init_db():
    """Membuat tabel-tabel yang dibutuhkan jika belum ada."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()

        # Tabel Penyetor
        cur.execute("""
            CREATE TABLE IF NOT EXISTS penyetor (
                id_penyetor INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                no_hp TEXT,
                alamat TEXT
            )
        """)

        # Tabel Kategori Rongsok
        cur.execute("""
            CREATE TABLE IF NOT EXISTS kategori (
                id_kategori INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_kategori TEXT NOT NULL UNIQUE
            )
        """)

        # Tabel Harga (menyimpan riwayat harga per kg)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS harga (
                id_harga INTEGER PRIMARY KEY AUTOINCREMENT,
                id_kategori INTEGER NOT NULL,
                harga_per_kg INTEGER NOT NULL,
                tanggal_berlaku TEXT NOT NULL,
                FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
            )
        """)

        # Tabel Saldo Awal
        cur.execute("""
            CREATE TABLE IF NOT EXISTS saldo_awal (
                id_saldo_awal INTEGER PRIMARY KEY AUTOINCREMENT,
                id_penyetor INTEGER NOT NULL,
                jumlah INTEGER NOT NULL,
                keterangan TEXT,
                tanggal TEXT,
                FOREIGN KEY (id_penyetor) REFERENCES penyetor(id_penyetor)
            )
        """)

        # Tabel Setoran
        cur.execute("""
            CREATE TABLE IF NOT EXISTS setoran (
                id_setoran INTEGER PRIMARY KEY AUTOINCREMENT,
                id_penyetor INTEGER NOT NULL,
                id_kategori INTEGER NOT NULL,
                berat_kg REAL NOT NULL,
                total_nilai INTEGER NOT NULL,
                status TEXT DEFAULT 'TERKONFIRMASI',
                tanggal TEXT,
                FOREIGN KEY (id_penyetor) REFERENCES penyetor(id_penyetor),
                FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
            )
        """)

        # Tabel Penarikan
        cur.execute("""
            CREATE TABLE IF NOT EXISTS penarikan (
                id_penarikan INTEGER PRIMARY KEY AUTOINCREMENT,
                id_penyetor INTEGER NOT NULL,
                jumlah INTEGER NOT NULL,
                id_admin INTEGER,
                tanggal TEXT,
                FOREIGN KEY (id_penyetor) REFERENCES penyetor(id_penyetor)
            )
        """)

        # Isi kategori rongsok dasar otomatis jika belum ada
        kategori_awal = ["Plastik", "Botol Plastik", "Kardus", "Dupleks", " barang elektronik", "Atom","Kertas", "Besi"]
        for nama_kat in kategori_awal:
            cur.execute(
                "INSERT OR IGNORE INTO kategori (nama_kategori) VALUES (?)",
                (nama_kat,),
            )

        conn.commit()
    finally:
        conn.close()
=======
﻿import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "rongsok_care.db"

def koneksi_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
>>>>>>> bfe2b1b14061b5e0374d42376ed3bc07eb29cbc1
