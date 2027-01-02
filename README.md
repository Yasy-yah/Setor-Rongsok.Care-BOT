# Rongsok Care Bot

**Sistem Informasi Pencatatan Setoran dan Tabungan Sampah Anorganik Berbasis Telegram Bot**

## Tentang Proyek

Rongsok Care Bot merupakan aplikasi berbasis Telegram Bot yang dikembangkan untuk membantu proses pencatatan setoran sampah anorganik dan tabungan warga pada Bank Sampah Melati PKK RT 02 RW 13.

Sistem ini bertujuan untuk mempermudah pengurus dalam mengelola data penyetor, mencatat transaksi setoran, mengelola harga sampah, serta memantau tabungan dan penarikan warga.

## Latar Belakang

Proses pencatatan setoran dan tabungan sampah membutuhkan pengelolaan data yang teratur agar transaksi setiap warga dapat tercatat dengan baik.

Melalui Rongsok Care Bot, diharapkan proses pencatatan menjadi lebih praktis, terstruktur, dan mudah dipantau oleh pengurus.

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
- Pencatatan saldo awal tabungan.
- Pencatatan penarikan tabungan.
- Informasi saldo tabungan warga.
- Riwayat transaksi dan laporan.

*Catatan: Fitur-fitur tersebut masih dalam tahap pengembangan dan dapat mengalami perubahan.*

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

## Panduan Instalasi

### 1. Persiapan

Sebelum menjalankan proyek, pastikan perangkat sudah memiliki:

- Python versi 3.10 atau lebih baru.
- Git.
- Visual Studio Code atau editor kode lainnya.
- Akun Telegram.

### 2. Clone Repository

Buka terminal atau PowerShell, kemudian jalankan perintah berikut:

```bash
git clone https://github.com/Yasy-yah/Setor-Rongsok.Care-BOT.git
```

### 3. Masuk ke Folder Proyek

```bash
cd Setor-Rongsok.Care-BOT
```

### 4. Membuat Virtual Environment

Virtual environment digunakan untuk memisahkan library proyek dari instalasi Python lainnya.

```bash
python -m venv venv
```

Aktifkan virtual environment.

Untuk Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Jika berhasil, akan muncul tulisan `(venv)` pada bagian awal terminal.

### 5. Install Library

Pastikan virtual environment sudah aktif, kemudian jalankan:

```bash
pip install -r requirements.txt
```

Perintah tersebut akan menginstal seluruh library yang dibutuhkan oleh proyek.

### 6. Konfigurasi Token Telegram Bot

Buat Telegram Bot melalui akun resmi Telegram BotFather.

Langkah-langkah:

1. Buka aplikasi Telegram.
2. Cari akun **@BotFather**.
3. Kirim perintah `/newbot`.
4. Ikuti instruksi untuk menentukan nama dan username bot.
5. Salin token API yang diberikan.

Selanjutnya, buat file `.env` di folder utama proyek dengan menyalin isi `.env.example`.

Contoh konfigurasi:

```env
BOT_TOKEN=masukkan_token_bot_di_sini
ADMIN_IDS=123456789
```

Ganti nilai tersebut dengan token bot dan ID Telegram admin yang sebenarnya.

**Penting:** Jangan membagikan token bot kepada orang lain dan jangan mengunggah file `.env` ke GitHub.

### 7. Menjalankan Program

Setelah konfigurasi selesai, jalankan perintah:

```bash
python src/main.py
```

Jika tidak terdapat kesalahan, bot akan berjalan dan siap digunakan melalui Telegram.

## Cara Penggunaan Bot

Rongsok Care Bot dirancang untuk digunakan oleh admin atau pengurus Bank Sampah Melati yang telah mendapatkan izin akses.

### 1. Membuka Bot

1. Buka aplikasi Telegram.
2. Cari username Rongsok Care Bot.
3. Tekan tombol **Start** atau kirim perintah `/start`.
4. Bot akan memeriksa hak akses pengguna.
5. Jika terdaftar sebagai admin, menu utama akan ditampilkan.

### 2. Mengelola Data Penyetor

Admin dapat menggunakan fitur pengelolaan penyetor untuk:

- Menambahkan data penyetor baru.
- Melihat data penyetor.
- Mengelola informasi penyetor.

Data penyetor digunakan sebagai identitas warga ketika melakukan transaksi setoran sampah.

### 3. Mencatat Setoran Sampah

Admin dapat melakukan pencatatan transaksi setoran dengan memasukkan informasi seperti:

- Nama penyetor.
- Kategori sampah.
- Berat sampah.
- Harga sampah per kilogram.

Sistem kemudian menghitung nilai setoran berdasarkan berat dan harga sampah yang berlaku.

### 4. Mengelola Harga Sampah

Admin dapat mengelola harga berdasarkan kategori sampah.

Pengelolaan harga diperlukan karena harga jual sampah dapat mengalami perubahan sesuai ketentuan Bank Sampah.

### 5. Mengelola Tabungan

Admin dapat melakukan pengelolaan tabungan warga, meliputi:

- Input saldo awal.
- Penambahan saldo dari transaksi setoran.
- Pencatatan penarikan tabungan.
- Pemeriksaan saldo tabungan.

Saldo tabungan dihitung berdasarkan saldo awal, total setoran, dan total penarikan.

### 6. Melihat Riwayat Transaksi

Admin dapat melihat riwayat transaksi untuk mengetahui aktivitas penyetoran dan penarikan tabungan yang telah dicatat dalam sistem.

## Hak Akses Pengguna

Untuk menjaga keamanan data, sistem menerapkan pembatasan hak akses.

| Pengguna | Hak Akses |
|---|---|
| Admin/Pengurus | Mengakses dan mengelola fitur bot |
| Pengguna selain admin | Tidak dapat mengakses menu pengelolaan |

Dengan demikian, seluruh proses pencatatan dan pengelolaan data dilakukan oleh admin yang telah terdaftar.

## Cara Menghentikan Program

Untuk menghentikan bot yang sedang berjalan, buka terminal tempat program dijalankan, kemudian tekan:

```text
CTRL + C
```

Program akan berhenti dan koneksi bot ditutup.

## Dokumentasi

Dokumentasi perencanaan proyek tersedia di folder `docs/`, meliputi:

- Hasil observasi mitra.
- Hasil wawancara mitra.
- Analisis kebutuhan sistem.
- Flowchart sistem.

## Status Proyek

**Dalam tahap pengembangan (Development).**

## Anggota Kelompok

1. Iyaz
2. Faiz
3. Yahya

---

Dikembangkan sebagai proyek Praktik Kerja Lapangan (PKL).
