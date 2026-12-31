
from __future__ import annotations

from datetime import datetime
from typing import Any

from src.database import koneksi_database


def _pastikan_tabel_setoran(conn: Any) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS setoran (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_penyetor INTEGER NOT NULL,
            kategori TEXT NOT NULL,
            berat_kg REAL NOT NULL,
            harga_per_kg REAL NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def _ambil_harga_aktif(conn: Any, kategori: str) -> float:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT harga_per_kg
        FROM kategori_rongsok
        WHERE nama = ? AND aktif = 1
        LIMIT 1
        """,
        (kategori,),
    )
    row = cur.fetchone()
    if not row:
        raise ValueError(f"Kategori tidak ditemukan atau tidak aktif: {kategori}")
    return float(row[0])


def catat_setoran(id_penyetor: int, kategori: str, berat_kg: float) -> dict[str, Any]:
    if berat_kg <= 0:
        raise ValueError("Berat setoran harus lebih dari 0 kg.")

    kategori_bersih = kategori.strip()
    if not kategori_bersih:
        raise ValueError("Kategori rongsok wajib diisi.")

    conn = koneksi_database()
    try:
        _pastikan_tabel_setoran(conn)
        cur = conn.cursor()

        # Pastikan penyetor ada dan aktif (sesuaikan nama kolom jika berbeda di repo)
        cur.execute(
            "SELECT id, aktif FROM penyetor WHERE id = ? LIMIT 1",
            (id_penyetor,),
        )
        penyetor = cur.fetchone()
        if not penyetor:
            raise ValueError(f"Penyetor dengan id {id_penyetor} tidak ditemukan.")
        if int(penyetor[1]) != 1:
            raise ValueError(f"Penyetor dengan id {id_penyetor} sedang tidak aktif.")

        # Snapshot harga saat transaksi
        harga_per_kg = _ambil_harga_aktif(conn, kategori_bersih)
        total = round(float(berat_kg) * harga_per_kg, 2)
        created_at = datetime.now().isoformat(timespec="seconds")

        cur.execute(
            """
            INSERT INTO setoran (
                id_penyetor, kategori, berat_kg, harga_per_kg, total, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (id_penyetor, kategori_bersih, float(berat_kg), harga_per_kg, total, created_at),
        )
        conn.commit()
        setoran_id = cur.lastrowid

        return {
            "id": setoran_id,
            "id_penyetor": id_penyetor,
            "kategori": kategori_bersih,
            "berat_kg": float(berat_kg),
            "harga_per_kg": harga_per_kg,
            "total": total,
            "created_at": created_at,
        }
    finally:
        conn.close()


def riwayat_setoran(id_penyetor: int, limit: int = 20) -> list[dict[str, Any]]:
    conn = koneksi_database()
    try:
        _pastikan_tabel_setoran(conn)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, id_penyetor, kategori, berat_kg, harga_per_kg, total, created_at
            FROM setoran
            WHERE id_penyetor = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (id_penyetor, limit),
        )
        rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "id_penyetor": r[1],
                "kategori": r[2],
                "berat_kg": r[3],
                "harga_per_kg": r[4],
                "total": r[5],
                "created_at": r[6],
            }
            for r in rows
        ]
    finally:
        conn.close()
#setoran.py belum jadi juga?
