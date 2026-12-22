# Rongsok Care Bot

**Sistem Informasi Pencatatan Setoran dan Tabungan Sampah Anorganik Berbasis Telegram Bot**

## Tentang Proyek

Rongsok Care Bot merupakan aplikasi berbasis Telegram Bot yang dikembangkan untuk membantu proses pencatatan setoran sampah anorganik dan tabungan warga pada Bank Sampah Melati PKK RT 02 RW 13.

Sistem ini bertujuan untuk mempermudah pengurus dalam mengelola data penyetor, mencatat transaksi setoran, mengelola harga sampah, serta memantau tabungan dan penarikan warga.

## Latar Belakang

Proses pencatatan setoran dan tabungan sampah membutuhkan pengelolaan data yang teratur agar transaksi setiap warga dapat tercatat dengan baik.

Melalui Rongsok Care Bot, diharapkan proses pencatatan menjadi lebih praktis, terstruktur, dan mudah dipantau oleh pengurus maupun pengguna yang diberikan akses.

## Tujuan

1. Mempermudah pencatatan setoran sampah anorganik.
2. Membantu pengelolaan data warga atau penyetor.
3. Mempermudah pengelolaan harga sampah berdasarkan kategori.
4. Membantu pencatatan tabungan dan penarikan warga.
5. Menyediakan informasi riwayat transaksi dan laporan.

## Fitur Utama

- Pengelolaan data penyetor.
- Pencatatan setoran sampah.
- Pengelolaan kategori dan harga sampah.
- Pencatatan tabungan warga.
- Pencatatan penarikan tabungan.
- Informasi saldo warga.
- Riwayat transaksi dan laporan.

*Catatan: Fitur-fitur di atas merupakan rencana pengembangan dan masih dalam tahap pengerjaan.*

## Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman |
| python-telegram-bot | Mengembangkan Telegram Bot |
| SQLite | Database penyimpanan data |
| python-dotenv | Mengelola konfigurasi token |
| Git & GitHub | Version control dan kolaborasi |
| Visual Studio Code | Editor kode program |

## Struktur Folder

```text
rongsok-care-bot/
├── src/
│   ├── main.py
│   ├── menu.py
│   ├── penyetor.py
│   ├── setoran.py
│   ├── admin.py
│   ├── database.py
│   └── config.py
│
├── docs/
│   ├── observasi.pdf
│   ├── wawancara.pdf
│   ├── kebutuhan_sistem.pdf
│   └── flowchart.png
│
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Anggota Kelompok

1. Iyaz
2. Faiz
3. Yahya

## Cara Menjalankan Program

1. Clone repository:

```bash
git clone https://github.com/Yasy-yah/Setor-Rongsok.Care-BOT.git
```

2. Masuk ke folder proyek:

```bash
cd Setor-Rongsok.Care-BOT
```

3. Install library:

```bash
pip install -r requirements.txt
```

4. Buat file `.env` berdasarkan `.env.example`, kemudian isi token Telegram Bot.

5. Jalankan program:

```bash
python src/main.py
```

## Dokumentasi

Dokumentasi perencanaan proyek tersedia di folder `docs/`, meliputi:
- Hasil observasi mitra.
- Hasil wawancara mitra.
- Analisis kebutuhan sistem.
- Flowchart sistem.

## Status Proyek

**Dalam tahap pengembangan (Development).**

---

Dikembangkan sebagai proyek Praktik Kerja Lapangan (PKL).