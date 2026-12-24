from typing import Any
from src.database import koneksi_database


def tambah_penyetor(
    id_penyetor: str,
    nama: str,
    alamat: str | None = None,
    no_telepon: str | None = None,
) -> dict[str, Any]:
    """Menambah data warga penyetor baru dengan ID unik."""
    id_bersih = id_penyetor.strip()
    nama_bersih = nama.strip()
    if not id_bersih or not nama_bersih:
        return {"ok": False, "pesan": "ID penyetor dan nama wajib diisi."}

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM penyetor WHERE id_penyetor = ?",
            (id_bersih,),
        )
        if cur.fetchone():
            return {"ok": False, "pesan": f"ID {id_bersih} sudah terdaftar."}

        cur.execute(
            """
            INSERT INTO penyetor (id_penyetor, nama, alamat, no_telepon)
            VALUES (?, ?, ?, ?)
            """,
            (id_bersih, nama_bersih, alamat, no_telepon),
        )
        conn.commit()
        return {"ok": True, "pesan": f"Penyetor {nama_bersih} ({id_bersih}) tersimpan."}
    finally:
        conn.close()


def lihat_penyetor(kata_kunci: str | None = None) -> list[dict[str, Any]]:
    """Menampilkan daftar penyetor (opsional filter nama/ID)."""
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        if kata_kunci:
            pola = f"%{kata_kunci.strip()}%"
            cur.execute(
                """
                SELECT id_penyetor, nama, alamat, no_telepon
                FROM penyetor
                WHERE nama LIKE ? OR id_penyetor LIKE ?
                ORDER BY nama ASC
                """,
                (pola, pola),
            )
        else:
            cur.execute(
                """
                SELECT id_penyetor, nama, alamat, no_telepon
                FROM penyetor
                ORDER BY nama ASC
                """
            )
        rows = cur.fetchall()
        return [
            {
                "id_penyetor": r[0],
                "nama": r[1],
                "alamat": r[2],
                "no_telepon": r[3],
            }
            for r in rows
        ]
    finally:
        conn.close()


def ubah_penyetor(
    id_penyetor: str,
    nama: str,
    alamat: str | None = None,
    no_telepon: str | None = None,
) -> dict[str, Any]:
    """Mengubah data penyetor tanpa mengganti id_penyetor."""
    nama_bersih = nama.strip()
    if not nama_bersih:
        return {"ok": False, "pesan": "Nama penyetor tidak boleh kosong."}

    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE penyetor
            SET nama = ?, alamat = ?, no_telepon = ?
            WHERE id_penyetor = ?
            """,
            (nama_bersih, alamat, no_telepon, id_penyetor.strip()),
        )
        conn.commit()
        if cur.rowcount == 0:
            return {"ok": False, "pesan": "Data penyetor tidak ditemukan."}
        return {"ok": True, "pesan": "Data penyetor berhasil diperbarui."}
    finally:
        conn.close()


def hapus_penyetor(id_penyetor: str) -> dict[str, Any]:
    """Menghapus penyetor hanya jika belum memiliki riwayat transaksi."""
    id_bersih = id_penyetor.strip()
    conn = koneksi_database()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM setoran WHERE id_penyetor = ? LIMIT 1",
            (id_bersih,),
        )
        punya_setoran = cur.fetchone() is not None

        cur.execute(
            "SELECT 1 FROM penarikan WHERE id_penyetor = ? LIMIT 1",
            (id_bersih,),
        )
        punya_penarikan = cur.fetchone() is not None

        if punya_setoran or punya_penarikan:
            return {
                "ok": False,
                "pesan": "Penyetor tidak bisa dihapus karena sudah punya riwayat transaksi.",
            }

        cur.execute("DELETE FROM penyetor WHERE id_penyetor = ?", (id_bersih,))
        conn.commit()
        if cur.rowcount == 0:
            return {"ok": False, "pesan": "Data penyetor tidak ditemukan."}
        return {"ok": True, "pesan": "Data penyetor berhasil dihapus."}
    finally:
        conn.close()