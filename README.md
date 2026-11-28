<div align="center">

# Katsu Userbot

**Automate. Connect. Create.**

Asisten Telegram modular berbasis Python dan Pyrogram untuk mengelola beberapa akun userbot, membantu administrasi komunitas, mengolah media, serta menyediakan berbagai utilitas dalam satu sistem.

<img src="https://raw.githubusercontent.com/katsucodeid/katsuuserbot/main/assets/katsu-userbot-logo.svg" alt="Katsu Userbot" width="320">

[![Stars](https://img.shields.io/github/stars/katsucodeid/katsuuserbot?style=for-the-badge&logo=github)](https://github.com/katsucodeid/katsuuserbot/stargazers)
[![Forks](https://img.shields.io/github/forks/katsucodeid/katsuuserbot?style=for-the-badge&logo=github)](https://github.com/katsucodeid/katsuuserbot/network/members)
[![Issues](https://img.shields.io/github/issues/katsucodeid/katsuuserbot?style=for-the-badge&logo=github)](https://github.com/katsucodeid/katsuuserbot/issues)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pyrogram](https://img.shields.io/badge/Pyrogram-Telegram%20API-229ED9?style=for-the-badge&logo=telegram&logoColor=white)](https://github.com/pyrogram/pyrogram)

</div>

---

## Daftar Isi

- [Tentang Katsu Userbot](#tentang-katsu-userbot)
- [Fungsi dan Fitur](#fungsi-dan-fitur)
- [Teknologi](#teknologi)
- [Persyaratan VPS](#persyaratan-vps)
- [Deploy ke VPS Ubuntu/Debian](#deploy-ke-vps-ubuntudebian)
- [Konfigurasi Environment](#konfigurasi-environment)
- [Menjalankan dan Mengelola Bot](#menjalankan-dan-mengelola-bot)
- [Perintah dan Penggunaan](#perintah-dan-penggunaan)
- [Pembaruan dari GitHub](#pembaruan-dari-github)
- [Struktur Repository](#struktur-repository)
- [Keamanan](#keamanan)
- [Troubleshooting](#troubleshooting)
- [Kontribusi](#kontribusi)

---

## Tentang Katsu Userbot

Katsu Userbot adalah sistem otomasi Telegram yang terdiri dari bot utama dan layanan multi-userbot. Bot utama menjadi pintu masuk untuk pengguna, menu, pengelolaan layanan, serta proses penambahan akun. Akun userbot yang terhubung dapat menjalankan modul-modul sesuai hak akses dan konfigurasi.

Repository ini dikembangkan secara modular. Setiap file di direktori PyroUbot/modules menangani kelompok fungsi tertentu sehingga fitur dapat dirawat dan dikembangkan secara terpisah. Saat ini repository berisi lebih dari 200 file modul; ketersediaan perintah tetap mengikuti modul yang berhasil dimuat, konfigurasi, dan hak akses pengguna.

### Tujuan penggunaan

- Membantu pekerjaan administrasi grup dan komunitas Telegram.
- Mengelola akun userbot dari satu bot utama.
- Mempercepat pekerjaan rutin melalui perintah dan tombol interaktif.
- Mengelola media, file, teks, serta berbagai kebutuhan utilitas.
- Menyediakan alat operasional untuk owner, admin, dan pengelola layanan.

## Fungsi dan Fitur

Fitur di bawah merupakan kelompok kemampuan yang tersedia melalui modul repository. Tidak semua fitur memerlukan konfigurasi yang sama; beberapa integrasi membutuhkan API key atau layanan eksternal.

### 1. Manajemen akun dan userbot

- Menambahkan dan mengelola akun userbot melalui alur yang disediakan bot.
- Menyimpan data sesi dan informasi akun melalui database.
- Mengelola beberapa akun userbot dalam satu instalasi.
- Mengatur prefix dan bahasa pengguna.
- Memeriksa status akun serta masa akses.
- Menjalankan ulang layanan dan memuat ulang modul sesuai dukungan modul terkait.

### 2. Administrasi Telegram

- Perangkat bantu pengelolaan grup dan anggota.
- Moderasi, pembersihan pesan, serta pengelolaan aktivitas grup.
- Broadcast dan pengiriman pesan.
- Tag seluruh anggota dan utilitas interaksi grup.
- Filter pesan dan sejumlah alat bantu administrasi.

### 3. Media dan konten

- Utilitas pengunduhan dan pencarian media dari sejumlah platform.
- Pengelolaan file, tautan, dan media Telegram.
- Konversi media serta alat bantu gambar.
- Pembuatan stiker, teks bergaya, logo, dan konten visual.
- Pembuatan tautan media dan pengelolaan berkas.

Dukungan tiap platform dapat berubah mengikuti API pihak ketiga dan pembaruan modul.

### 4. Utilitas harian

- Kalkulator dan konversi.
- Pembuatan serta pembacaan QR code.
- Pencarian informasi, pengguna, dan konten.
- Cuaca, informasi lokasi, dan utilitas jaringan.
- Catatan dan pengingat.
- Terjemahan dan pemrosesan teks.

### 5. Hiburan

- Permainan dan aktivitas interaktif.
- Konten anime, gambar, kutipan, dan hiburan.
- Alat bantu teks, stiker, serta konten kreatif.

### 6. Logging dan pemantauan

- Logger pesan sesuai aturan modul logger.
- Pencatatan aktivitas dan log operasional.
- Informasi status sistem dan statistik.
- Notifikasi startup kepada owner yang terdaftar.
- Notifikasi setelah proses restart yang menyimpan tujuan pemberitahuan.

### 7. Panel dan alat khusus owner

Owner memiliki sejumlah alat operasional, antara lain:

| Perintah | Fungsi |
|---|---|
| ownercmd | Menampilkan daftar perintah khusus owner. |
| addowner [user_id] | Menambahkan owner. |
| getowners | Melihat daftar owner. |
| ownerpanel | Melihat ringkasan operasional dan bisnis. |
| securitycheck | Memeriksa konfigurasi penting. |
| customer [id/username] | Melihat informasi customer. |
| invoice | Membuat catatan invoice manual. |
| auditlog | Melihat aktivitas penting. |
| health | Memeriksa status userbot aktif. |
| obc | Broadcast berdasarkan segmen pengguna. |
| ownersaran | Melihat saran pengembangan fitur. |

Perintah owner hanya dapat digunakan oleh ID yang memiliki akses owner.

### 8. KatsuDroid (opsional)

Repository juga menyediakan modul dan konfigurasi untuk integrasi KatsuDroid dengan model bahasa lokal. Integrasi ini bersifat opsional dan membutuhkan model serta layanan inference lokal yang disiapkan secara terpisah. Mengisi variabel KatsuDroid saja tidak otomatis mengunduh atau menjalankan model AI.

---

## KatsuCoinID (KCI)

Katsu Userbot menyediakan wallet KCI internal untuk reward komunitas, transfer antar pengguna, dan pembayaran paket Premium/Ultra. Owner dan Developer yang terdaftar memiliki saldo unlimited. Pengguna dapat memakai `/kci`, `/dailykci`, `/tf <user_id> <jumlah>`, `/kcitx`, `/buykci`, dan `/upgradekci`. Owner/Developer juga dapat memberikan reward melalui `/kciaward`.

**Catatan:** KCI pada tahap ini adalah kredit internal yang disimpan di MongoDB bot, bukan token blockchain atau saldo rupiah yang dapat dicairkan. Harga acuan Rp100 hanya digunakan untuk menghitung biaya paket internal. Saldo bot belum tersinkron otomatis dengan website KatsuCoinID di Katsuweb. Detail perintah, reward, biaya paket, notifikasi transfer, dan batasan teknis tersedia di [docs/KATSUCOINID.md](docs/KATSUCOINID.md).

---

## Teknologi

| Komponen | Kegunaan |
|---|---|
| Python 3.10+ | Runtime aplikasi. |
| Pyrogram (fork yang dipasang dari Git) | Komunikasi dengan Telegram API. |
| PyTgCalls / NTgCalls | Dukungan fitur panggilan dan streaming yang memerlukannya. |
| MongoDB | Penyimpanan data aplikasi dan sesi userbot. |
| aiohttp dan httpx | Komunikasi HTTP asinkron. |
| yt-dlp dan pustaka media lain | Mendukung sejumlah fungsi media. |
| python-dotenv | Membaca konfigurasi dari file .env. |

## Persyaratan VPS

### Rekomendasi

| Komponen | Rekomendasi |
|---|---|
| OS | Ubuntu 22.04/24.04 LTS atau Debian yang masih didukung. |
| CPU | 2 vCPU atau lebih. |
| RAM | 2 GB atau lebih untuk penggunaan ringan-menengah; sesuaikan dengan jumlah userbot dan modul aktif. |
| Storage | 10 GB atau lebih, tergantung cache dan kebutuhan media. |
| Python | 3.10 atau lebih baru. |
| Database | MongoDB lokal atau MongoDB Atlas. |
| Koneksi | Internet stabil dan akses keluar ke Telegram API serta layanan yang digunakan. |

Spesifikasi di atas merupakan rekomendasi awal, bukan batas minimum yang dijamin. Beban akan meningkat jika banyak userbot aktif, proses media berjalan bersamaan, atau integrasi tambahan digunakan.

---

## Deploy ke VPS Ubuntu/Debian

Panduan berikut menggunakan Ubuntu/Debian dengan akses SSH dan akun yang memiliki hak sudo.

### 1. Masuk ke VPS dan perbarui sistem

    ssh username@IP_VPS
    sudo apt update
    sudo apt upgrade -y

### 2. Pasang paket sistem

    sudo apt install -y git python3 python3-venv python3-pip python3-dev build-essential ffmpeg curl ca-certificates

Pastikan versi Python:

    python3 --version

Gunakan Python 3.10 atau lebih baru.

### 3. Clone repository

    git clone https://github.com/katsucodeid/katsuuserbot.git
    cd katsuuserbot

Jika repository sudah pernah di-clone:

    cd katsuuserbot
    git pull --ff-only

### 4. Buat virtual environment

    python3 -m venv .venv
    source .venv/bin/activate

Aktifkan kembali environment ini setiap kali menjalankan perintah instalasi atau menjalankan bot secara manual.

### 5. Instal dependency Python

    python -m pip install --upgrade pip setuptools wheel
    pip install -r requirements.txt

Proses instalasi dapat memerlukan waktu karena beberapa dependency menangani media, jaringan, dan panggilan Telegram.

> Node.js bukan persyaratan wajib untuk menjalankan entry point bot pada konfigurasi repository saat ini.

### 6. Siapkan database MongoDB

Katsu Userbot memerlukan MongoDB. Pilih salah satu:

**Opsi A — MongoDB Atlas**

1. Buat cluster di [MongoDB Atlas](https://www.mongodb.com/atlas).
2. Buat database user dan password.
3. Atur Network Access agar IP VPS diizinkan.
4. Salin connection string dari Atlas.
5. Masukkan connection string tersebut ke variabel MONGO_URL pada file .env.

Contoh format:

    MONGO_URL=mongodb+srv://USERNAME:PASSWORD@cluster.example.mongodb.net/katsu

Ganti seluruh bagian contoh dengan informasi cluster milik sendiri. Encode karakter khusus pada username/password sesuai aturan URI.

**Opsi B — MongoDB di VPS**

Jika MongoDB sudah terpasang dan berjalan pada VPS yang sama, gunakan:

    MONGO_URL=mongodb://127.0.0.1:27017

Pastikan service MongoDB aktif dan hanya dapat diakses oleh jaringan yang memang diperlukan. Jangan membuka port database ke internet tanpa pengamanan.

### 7. Buat dan isi file environment

Salin template:

    cp sample.env .env
    nano .env

Isi variabel wajib berikut:

    MAX_BOT=100
    DEVS=
    API_ID=ISI_API_ID
    API_HASH=ISI_API_HASH
    BOT_TOKEN=ISI_BOT_TOKEN
    OWNER_ID=ID_TELEGRAM_OWNER
    OWNER_IDS=
    BLACKLIST_CHAT=
    RMBG_API=
    MONGO_URL=mongodb://127.0.0.1:27017
    LOGS_MAKER_UBOT=

Keterangan:

| Variabel | Wajib | Keterangan |
|---|---:|---|
| API_ID | Ya | API ID aplikasi Telegram. |
| API_HASH | Ya | API Hash aplikasi Telegram. |
| BOT_TOKEN | Ya | Token bot utama dari BotFather. |
| OWNER_ID | Ya | Telegram numeric user ID owner utama. |
| MONGO_URL | Ya | URI koneksi MongoDB. |
| MAX_BOT | Tidak | Batas jumlah userbot; default 100. |
| OWNER_IDS | Tidak | ID owner tambahan, dipisahkan spasi. |
| DEVS | Tidak | ID developer, dipisahkan spasi. |
| BLACKLIST_CHAT | Tidak | ID chat yang diblokir, dipisahkan spasi. |
| RMBG_API | Tidak | API untuk fitur remove background. |
| LOGS_MAKER_UBOT | Tidak | ID chat/channel log yang digunakan modul terkait. |

Variabel integrasi tambahan yang tersedia di sample.env:

    # Pembayaran Pakasir (opsional)
    PAKASIR_SLUG=
    PAKASIR_API_KEY=
    PAKASIR_PAYMENT_METHOD=qris
    PAKASIR_POLL_INTERVAL=30

    # KatsuDroid / model lokal (opsional)
    KATSU_MODEL_PATH=
    KATSU_LLM_URL=http://127.0.0.1:8081
    KATSU_LLM_MODEL=local
    KATSU_MAX_TOKENS=384
    KATSU_TEMPERATURE=0.7
    KATSU_HISTORY_TURNS=4
    KATSU_TIMEOUT=180

Jangan mengisi API key dengan nilai contoh. Kosongkan integrasi opsional yang tidak digunakan.

### 8. Dapatkan kredensial Telegram

**Bot Token**

1. Buka [@BotFather](https://t.me/BotFather).
2. Kirim /newbot.
3. Ikuti instruksi pembuatan bot.
4. Salin token ke BOT_TOKEN.

**API ID dan API Hash**

1. Buka [my.telegram.org](https://my.telegram.org).
2. Login menggunakan akun Telegram.
3. Buka API development tools.
4. Buat aplikasi dan salin API ID serta API Hash.

**Telegram numeric user ID**

Gunakan bot pemeriksa ID Telegram tepercaya untuk mengetahui numeric user ID milik owner, kemudian masukkan ke OWNER_ID. Jangan memasukkan username dengan awalan @.

### 9. Jalankan untuk pengujian pertama

Pastikan masih berada di direktori repository dan virtual environment aktif:

    source .venv/bin/activate
    python -m PyroUbot

Jika konfigurasi wajib belum lengkap, aplikasi akan menampilkan variabel yang harus diisi. Jika startup berhasil, owner akan menerima notifikasi informasi runtime dan VPS.

Hentikan proses manual dengan Ctrl+C setelah pengujian selesai.

---

## Menjalankan dan Mengelola Bot

Untuk VPS produksi, gunakan **systemd** agar bot berjalan di background dan dapat otomatis dijalankan kembali ketika proses berhenti.

### 1. Buat service systemd

Contoh di bawah menggunakan:

- Direktori project: /home/ubuntu/katsuuserbot
- Virtual environment: /home/ubuntu/katsuuserbot/.venv

Buat file service:

    sudo nano /etc/systemd/system/katsuuserbot.service

Isi:

    [Unit]
    Description=Katsu Userbot Telegram Service
    After=network-online.target
    Wants=network-online.target

    [Service]
    Type=simple
    User=ubuntu
    WorkingDirectory=/home/ubuntu/katsuuserbot
    ExecStart=/home/ubuntu/katsuuserbot/.venv/bin/python -m PyroUbot
    Restart=always
    RestartSec=5
    Environment=PYTHONUNBUFFERED=1

    [Install]
    WantedBy=multi-user.target

Sesuaikan User, WorkingDirectory, dan ExecStart dengan lokasi project serta nama akun Linux VPS milik sendiri. File .env dibaca dari direktori kerja project.

### 2. Aktifkan service

    sudo systemctl daemon-reload
    sudo systemctl enable --now katsuuserbot

### 3. Periksa status

    sudo systemctl status katsuuserbot

### 4. Lihat log realtime

    sudo journalctl -u katsuuserbot -f

### 5. Perintah pengelolaan service

    # Restart
    sudo systemctl restart katsuuserbot

    # Stop
    sudo systemctl stop katsuuserbot

    # Start
    sudo systemctl start katsuuserbot

    # Status
    sudo systemctl status katsuuserbot

    # Log terbaru
    sudo journalctl -u katsuuserbot -n 100 --no-pager

> Jika bot dijalankan menggunakan systemd, jangan menjalankan instance kedua secara manual dengan konfigurasi yang sama. Dua proses bersamaan dapat menimbulkan konflik polling bot atau akses resource.

---

## Perintah dan Penggunaan

### Bot utama

Setelah service aktif:

1. Buka bot Telegram yang tokennya dimasukkan ke BOT_TOKEN.
2. Kirim /start.
3. Ikuti menu yang ditampilkan untuk melihat layanan dan alur penambahan userbot.
4. Gunakan tombol menu atau perintah bantuan untuk mengetahui fungsi yang tersedia.

### Userbot

Setelah akun userbot berhasil ditambahkan, gunakan prefix yang dikonfigurasi untuk akun tersebut. Pada instalasi yang menggunakan prefix titik, contoh perintahnya:

    .help
    .ping
    .gitpull

Perintah dan fitur yang dapat dipakai bergantung pada modul yang dimuat serta hak akses akun.

### Melihat daftar fitur

Gunakan perintah .help. Menu bantuan menampilkan modul yang tersedia. Pilih nama modul untuk melihat petunjuk dan perintah spesifiknya. Ini merupakan referensi paling akurat untuk fitur yang sedang aktif pada instalasi.

### Perintah owner

Owner dapat menggunakan menu ownercmd untuk melihat daftar perintah administratif. Beberapa perintah owner yang tersedia antara lain ownerpanel, securitycheck, getowners, health, dan auditlog.

---

## Pembaruan dari GitHub

### Cara manual

Masuk ke direktori project:

    cd /home/ubuntu/katsuuserbot
    git pull --ff-only
    sudo systemctl restart katsuuserbot

Jika dependency berubah pada commit terbaru, aktifkan virtual environment dan instal ulang:

    cd /home/ubuntu/katsuuserbot
    source .venv/bin/activate
    pip install -r requirements.txt
    sudo systemctl restart katsuuserbot

### Melalui perintah updater

Modul updater menyediakan gitpull dan update untuk owner. Bot akan mengambil perubahan Git dengan mode fast-forward dan melakukan restart ketika ada commit baru. Setelah proses startup berhasil, bot akan mencoba mengirim notifikasi kembali ke chat asal perintah.

Pastikan repository VPS tidak memiliki perubahan lokal yang belum disimpan sebelum menjalankan Git pull.

---

## Struktur Repository

    katsuuserbot/
    ├── PyroUbot/
    │   ├── __init__.py          # Inisialisasi bot dan komponen utama
    │   ├── __main__.py          # Entry point dan urutan startup
    │   ├── config.py            # Pembacaan serta validasi environment
    │   ├── core/
    │   │   ├── database/        # Operasi database dan data userbot
    │   │   ├── function/        # Loader plugin dan fungsi inti
    │   │   └── helpers/         # Helper, decorator, dan utilitas
    │   └── modules/             # Modul fitur Telegram
    ├── assets/                  # Aset visual repository
    ├── bahasa/                  # Berkas bahasa/lokalisasi
    ├── docs/                    # Dokumentasi tambahan
    ├── scripts/                 # Script pendukung
    ├── storage/                 # Aset dan data pendukung runtime
    ├── tests/                   # Pengujian
    ├── requirements.txt         # Dependency Python
    ├── sample.env               # Template konfigurasi
    ├── start.sh                 # Entry point sederhana
    ├── installnode.sh           # Script instalasi Node.js opsional
    ├── README.md                # Dokumentasi utama
    └── LICENSE                  # Informasi lisensi

---

## Keamanan

- Jangan pernah mengunggah file .env ke GitHub.
- Jangan membagikan BOT_TOKEN, API_HASH, connection string database, atau session Telegram.
- Pastikan OWNER_ID berisi numeric ID yang benar.
- Berikan akses VPS dan database hanya kepada pihak tepercaya.
- Batasi akses jaringan MongoDB; jangan membuka port database ke publik tanpa autentikasi dan firewall.
- Gunakan HTTPS/TLS pada koneksi database cloud jika disediakan oleh provider.
- Patuhi ketentuan Telegram dan kebijakan platform yang diintegrasikan.
- Gunakan fitur broadcast dan otomasi secara bertanggung jawab agar tidak mengganggu pengguna lain.

File .env, session, cookie, dan log lokal telah dicantumkan dalam .gitignore. Tetap periksa perubahan sebelum melakukan commit.

## Troubleshooting

| Masalah | Pemeriksaan / solusi |
|---|---|
| Bot tidak merespons /start | Periksa BOT_TOKEN, koneksi VPS, dan log service. Pastikan hanya ada satu proses bot utama. |
| Konfigurasi wajib belum lengkap | Periksa API_ID, API_HASH, BOT_TOKEN, OWNER_ID, dan MONGO_URL pada .env. |
| Gagal terhubung ke MongoDB | Periksa URI, username/password, IP allowlist Atlas, serta status service MongoDB. |
| Dependency gagal dipasang | Periksa versi Python, paket sistem, koneksi internet, lalu ulangi instalasi dalam virtual environment. |
| Userbot gagal login | Periksa koneksi Telegram, proses verifikasi, dan status sesi akun. Jangan membagikan kode OTP atau session. |
| Bot berhenti setelah restart VPS | Pastikan service telah diaktifkan dengan systemctl enable dan periksa journalctl. |
| Git pull ditolak | Periksa perubahan lokal dan status branch. Hindari menggunakan reset paksa sebelum membuat backup. |
| Fitur tertentu tidak muncul | Periksa menu .help, log startup, konfigurasi API opsional, dan hak akses pengguna. |

Untuk mengambil detail error terbaru:

    sudo journalctl -u katsuuserbot -n 200 --no-pager

---

## Kontribusi

Kontribusi pengembangan, laporan bug, dan usulan fitur dipersilakan melalui GitHub:

- Repository: [katsucodeid/katsuuserbot](https://github.com/katsucodeid/katsuuserbot)
- Issues: [Laporkan masalah atau usulkan fitur](https://github.com/katsucodeid/katsuuserbot/issues)
- Pull Requests: [Kirim kontribusi kode](https://github.com/katsucodeid/katsuuserbot/pulls)

Sebelum mengirim perubahan, pastikan kode mengikuti struktur modul yang sudah ada dan tidak menyertakan kredensial pribadi.

---

<div align="center">

**Katsu Userbot — Automate. Connect. Create.**

Dikembangkan untuk membantu workflow Telegram menjadi lebih praktis dan terorganisir.

</div>
