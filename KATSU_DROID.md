# KatsuDroid V.0.0.1 — Panduan VPS

KatsuDroid adalah fitur percakapan AI lokal untuk Katsu Userbot. Inferensi memakai llama.cpp dan model GGUF SOVIA AI 3B (Q4_K_M), yang difine-tune untuk Bahasa Indonesia dan berjalan di CPU. Model tidak disimpan di Git.

## Kebutuhan VPS

- Linux 64-bit, CPU x86_64 atau ARM64 yang didukung runtime.
- RAM **8 GB minimum realistis**, 16 GB disarankan; VPS 4 GB tidak direkomendasikan untuk model 3B.
- Ruang disk kosong minimal 4 GB (model sekitar 1,8 GB ditambah runtime/cache).
- Internet hanya untuk memasang runtime dan mengunduh model pertama kali.
- CPU 4 core minimum; 8 core lebih nyaman. GPU tidak wajib.

SOVIA AI 3B merupakan model 3B Q4_K_M berbasis Qwen2.5-3B-Instruct. Model card menyebut penggunaan CPU, kebutuhan minimum 8 GB RAM, dan merekomendasikan 16 GB. Model kecil tetap bisa membuat kesalahan; ini bukan pengganti model frontier dan tidak mempunyai pengetahuan real-time. Baca [model card](https://huggingface.co/soviaai212/SOVIA-AI-3B).

## Instalasi runtime dan model

Dari root repository:

```bash
bash scripts/install_katsudroid.sh
bash scripts/run_katsudroid.sh
```

Perintah pertama memasang runtime llama.cpp. Perintah kedua mengunduh model Q4_K_M saat pertama kali dijalankan, lalu menjalankan server hanya di `127.0.0.1:8080`. Biarkan proses ini tetap hidup. Untuk produksi, jalankan lewat systemd atau supervisor.

Jangan membuka port 8080 ke internet. Userbot mengakses endpoint loopback pada VPS yang sama.

## Konfigurasi .env

Tambahkan ke file `.env` Katsu Userbot:

```env
KATSU_DROID_URL=http://127.0.0.1:8080/v1/chat/completions
KATSU_DROID_MODEL=soviaai212/SOVIA-AI-3B:Q4_K_M
KATSU_DROID_CTX_SIZE=2048
KATSU_DROID_THREADS=0
KATSU_DROID_MAX_TOKENS=384
KATSU_DROID_TEMPERATURE=0.65
KATSU_DROID_HISTORY=6
KATSU_DROID_TIMEOUT=180
```

Restart Katsu Userbot setelah menambahkan konfigurasi. Tidak ada token AI cloud yang diperlukan. Dependency HTTP sudah tersedia melalui aiohttp di requirements.txt.

## Penggunaan Telegram

- `.kd Halo, apa kabar?`
- `.kd jelaskan perbedaan RAM dan storage`
- `.kd 125 dikali 8`
- `.kd reset` untuk menghapus konteks chat saat ini
- `.kd status` untuk memeriksa koneksi server AI

Riwayat percakapan disimpan sementara di RAM proses userbot (per chat dan pengirim), dibatasi jumlah giliran, dan hilang saat userbot restart. Perhitungan dasar dievaluasi terpisah dengan parser AST aman, bukan ditebak model.

## Catatan penting dan batasan

1. Model dan runtime **tidak ikut commit Git**. File model sekitar 1,8 GB diunduh ke cache Hugging Face oleh llama.cpp.
2. Versi awal ini memakai satu slot inferensi agar RAM VPS tidak melonjak karena banyak permintaan bersamaan.
3. Matematika mendukung ekspresi numerik, operasi tambah/kurang/kali/bagi, modulo, pangkat, tanda kurung, dan angka yang ditulis umum dalam Bahasa Indonesia. Soal cerita kompleks masih perlu dipahami model.
4. Model dapat keliru pada fakta, instruksi rumit, atau jawaban panjang. Informasi terbaru tidak tersedia tanpa sumber eksternal.
5. Jika RAM VPS kurang dari 8 GB, jangan memaksakan model ini. Periksa spesifikasi VPS terlebih dahulu dan pilih model yang lebih kecil pada versi berikutnya.
6. KatsuDroid hanya dapat digunakan setelah runtime lokal berjalan. Perintah `.kd status` membantu memeriksa statusnya.

## Menjalankan otomatis dengan systemd (opsional)

Setelah runtime dan model berhasil dijalankan manual minimal sekali, salin template service dan sesuaikan nama pengguna serta lokasi clone:

```bash
sudo cp scripts/katsudroid.service.example /etc/systemd/system/katsudroid.service
sudo nano /etc/systemd/system/katsudroid.service
sudo systemctl daemon-reload
sudo systemctl enable --now katsudroid
sudo systemctl status katsudroid
```

Ganti setiap `YOUR_LINUX_USER` dengan user Linux VPS dan sesuaikan path jika repo tidak berada di `/home/USER/katsuuserbot`. Service memakai user Linux tersebut, bukan root, dan hanya bind ke loopback.
