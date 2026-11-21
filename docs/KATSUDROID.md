# KatsuDroid V.0.0.1 — AI lokal di VPS

KatsuDroid adalah modul percakapan lokal untuk KatsuUserbot. Inferensi berjalan di VPS melalui `llama.cpp` dan model berformat GGUF. Modul Telegram tidak mengirim prompt ke penyedia AI eksternal.

## Komponen

- **Runtime:** `llama-server` dari proyek `ggml-org/llama.cpp`.
- **Model:** GGUF Instruct multilingual yang mendukung bahasa Indonesia.
- **Chat:** endpoint kompatibel OpenAI di loopback `127.0.0.1:8081`.
- **Matematika:** parser AST terbatas; tidak menggunakan `eval()`.
- **Riwayat:** memori proses per akun Telegram, chat, dan pengguna; maksimal delapan giliran secara default. Riwayat hilang saat proses userbot restart dan dapat dihapus dengan `.kd reset`.

## 1. Periksa spesifikasi VPS

Jalankan:

```bash
free -h
nproc
df -h
```

Atau gunakan pemeriksaan otomatis yang sudah disediakan:

```bash
bash scripts/check_katsudroid_vps.sh
```

Script tersebut membaca RAM total/tersedia, jumlah core, arsitektur, dan ruang disk, lalu memberi saran ukuran model awal. Jalankan langsung di VPS tujuan; hasilnya tidak bisa diketahui dari GitHub.
RAM yang tersedia untuk model adalah RAM setelah dikurangi kebutuhan OS, MongoDB, dan KatsuUserbot. Jangan memilih model hanya berdasarkan ukuran file: bobot model, KV cache, context length, dan buffer inference juga menggunakan RAM.

Pedoman awal konservatif (bukan jaminan performa):

| RAM VPS | Pilihan awal |
|---|---|
| 1–2 GB | Model 0.5B–1B Q4, konteks 1.024–2.048; tetap berisiko jika layanan lain memakai RAM |
| 4 GB | Model sekitar 0.5B–1.5B Q4, konteks 1.024–2.048; kemampuan lebih terbatas |
| 8 GB | Model sekitar 3B Q4, konteks 2.048; SOVIA AI 3B merupakan opsi awal |
| 16 GB+ | Model 7B–8B Q4 atau lebih besar sesuai RAM bebas |

Model kecil dapat menjawab bahasa Indonesia sederhana, tetapi kemampuan memahami nuansa, penalaran panjang, dan akurasi pengetahuan umumnya lebih terbatas. Tidak ada model yang menjamin jawaban benar untuk semua pertanyaan.

### Rekomendasi model Bahasa Indonesia

Untuk VPS dengan RAM minimal 8 GB, salah satu opsi awal adalah [SOVIA AI 3B Q4_K_M](https://huggingface.co/soviaai212/SOVIA-AI-3B), file sekitar 1,8 GB, berbasis Qwen2.5-3B-Instruct dan berlisensi Apache 2.0. Model card menyarankan RAM 8 GB minimum dan 16 GB untuk penggunaan lebih nyaman. Model ini difine-tune khusus Bahasa Indonesia, tetapi data fine-tuning yang dicantumkan relatif kecil (287 contoh), sehingga tetap dapat keliru dan bukan model kelas atas. Jangan memaksakan model 3B pada VPS 4 GB.

## 2. Bangun runtime llama.cpp

Dari direktori repo:

```bash
chmod +x scripts/install_katsudroid.sh
bash scripts/install_katsudroid.sh
```
Script ini membangun runtime CPU untuk Debian/Ubuntu. Proses build memerlukan koneksi internet, compiler, CMake, dan ruang disk. Model tidak diunduh otomatis.

Dokumentasi runtime: https://github.com/ggml-org/llama.cpp/tree/master/tools/server

## 3. Pilih dan tempatkan model

Pilih file GGUF *Instruct* yang:
- menyebut dukungan multilingual/bahasa Indonesia atau telah diuji untuk bahasa Indonesia;
- memiliki lisensi yang mengizinkan penggunaan Anda;
- ukuran quantization Q4 yang sesuai dengan RAM bebas;
- berasal dari penerbit/repository yang dapat dipercaya.

Letakkan file, misalnya, di:

```text
/home/USERNAME/katsudroid/models/model-instruct-q4.gguf
```
Jangan commit file model ke GitHub. Ukurannya besar dan lisensi model tetap berlaku.

## 4. Jalankan server lokal

Contoh (ubah path sesuai file model):

```bash
mkdir -p "$HOME/katsudroid/models"
llama-server \
  -m "$HOME/katsudroid/models/model-instruct-q4.gguf" \
  --host 127.0.0.1 \
  --port 8081 \
  -c 4096 (turunkan ke 2048 jika RAM terbatas) \
  -np 1
```
`-np 1` membatasi satu slot inferensi agar penggunaan RAM lebih terkendali. Jangan mengubah host menjadi `0.0.0.0` atau membuka port 8081 ke internet. Server lokal ini tidak memerlukan API key karena hanya diakses melalui loopback; jangan mem-proxy endpoint tanpa autentikasi.

Tes:

```bash
curl http://127.0.0.1:8081/health
```
## 5. Konfigurasi KatsuUserbot

Tambahkan ke `.env`:

```env
KATSU_MODEL_PATH=/home/USERNAME/katsudroid/models/model-instruct-q4.gguf
KATSU_LLM_URL=http://127.0.0.1:8081
KATSU_LLM_MODEL=local
KATSU_MAX_TOKENS=768
KATSU_TEMPERATURE=0.65
KATSU_TOP_P=0.9
KATSU_REPEAT_PENALTY=1.08
KATSU_HISTORY_TURNS=8
KATSU_TIMEOUT=240
```
Restart KatsuUserbot setelah mengubah konfigurasi. Modul KatsuDroid otomatis terdeteksi oleh loader plugin.

## 6. Perintah Telegram

| Perintah | Fungsi |
|---|---|
| `.kd Halo, apa kabar?` | Percakapan dengan model lokal |
| `.katsudroid status` | Memeriksa konfigurasi dan health server |
| `.kd reset` | Menghapus konteks percakapan untuk chat/pengguna itu |

Prefix mengikuti konfigurasi prefix userbot Anda.

## Catatan privasi dan batasan

- Prompt dikirim dari modul ke `llama-server` di loopback VPS, bukan ke layanan AI cloud.
- Unduhan runtime/model membutuhkan internet; setelah file tersedia, inferensi dapat berjalan offline.
- Riwayat percakapan berada di RAM proses (maksimal 256 sesi aktif), tidak disimpan permanen, dan hilang saat userbot restart. Riwayat dipisahkan per akun, chat, dan pengirim.
- Perhitungan dasar yang dikenali diproses oleh parser aman. Pertanyaan matematika kompleks yang tidak dikenali akan diteruskan ke model dan perlu diverifikasi.
- Model lokal dapat salah, berhalusinasi, atau gagal memahami bahasa gaul/kalimat ambigu. Versi ini adalah fondasi awal, bukan klaim pemahaman sempurna.


## 7. Menjalankan model otomatis saat VPS menyala

Template systemd tersedia di `scripts/katsudroid.service.example`. Salin, lalu ubah `YOUR_LINUX_USER` dan nama file GGUF sesuai lokasi sebenarnya:

```bash
sudo cp scripts/katsudroid.service.example /etc/systemd/system/katsudroid.service
sudo nano /etc/systemd/system/katsudroid.service
sudo systemctl daemon-reload
sudo systemctl enable --now katsudroid
sudo systemctl status katsudroid
```

Service berjalan dengan user Linux biasa, bukan root, dan hanya membuka endpoint pada `127.0.0.1:8081`. Jangan expose port ini ke internet. KatsuUserbot dan model server harus berjalan pada VPS yang sama.

## 8. Peningkatan kualitas percakapan

Prompt sistem KatsuDroid kini memberi arahan lebih kuat untuk memahami bahasa Indonesia sehari-hari, typo, singkatan, konteks rujukan, analisis bertahap, matematika, pemrograman, penulisan, serta kejujuran saat tidak mengetahui jawaban. Jawaban tetap bergantung pada kemampuan model GGUF yang dipilih; prompt tidak dapat mengubah model kecil menjadi model besar.

Parameter generasi dapat disesuaikan melalui `.env`:

- `KATSU_MAX_TOKENS`: panjang maksimum jawaban (64–2048; default 768).
- `KATSU_TEMPERATURE`: variasi jawaban (default 0.65; lebih rendah cenderung konsisten).
- `KATSU_TOP_P`: sampling nucleus (default 0.9).
- `KATSU_REPEAT_PENALTY`: mengurangi pengulangan (default 1.08).
- `KATSU_HISTORY_TURNS`: jumlah giliran yang disertakan (default 8; maksimal 16).

Permintaan dari percakapan yang sama diproses berurutan untuk menjaga urutan konteks. Untuk hasil terbaik, gunakan model Instruct yang lebih kuat dan context size server yang cukup. Jika RAM terbatas, turunkan context size dan `KATSU_MAX_TOKENS`; jangan memaksakan pengaturan tinggi pada VPS kecil.