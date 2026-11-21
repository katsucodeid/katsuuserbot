# KatsuDroid V.0.0.1 — AI lokal di VPS

KatsuDroid adalah modul percakapan lokal untuk KatsuUserbot. Inferensi berjalan di VPS melalui `llama.cpp` dan model berformat GGUF. Modul Telegram tidak mengirim prompt ke penyedia AI eksternal.

## Komponen

- **Runtime:** `llama-server` dari proyek `ggml-org/llama.cpp`.
- **Model:** GGUF Instruct multilingual yang mendukung bahasa Indonesia.
- **Chat:** endpoint kompatibel OpenAI di loopback `127.0.0.1:8081`.
- **Matematika:** parser AST terbatas; tidak menggunakan `eval()`.
- **Konteks:** setiap perintah berdiri sendiri. Tidak ada riwayat chat yang disimpan atau dikirim ke model; konteks dipahami dari isi pertanyaan saat itu.

## 1. Persiapan VPS dan model

Tidak perlu menjalankan pemeriksaan RAM atau mengisi parameter token, temperature, top-p, maupun riwayat. KatsuDroid memakai nilai internal konservatif dari `katsudroid.py`. Pilih model GGUF Instruct yang sesuai dengan kapasitas server; model yang terlalu besar tetap dapat membuat proses kehabisan memori atau berjalan lambat.

Salah satu opsi model berbahasa Indonesia adalah [SOVIA AI 3B](https://huggingface.co/soviaai212/SOVIA-AI-3B). Periksa kebutuhan perangkat dan lisensinya sebelum digunakan. Model kecil lebih ringan tetapi umumnya memiliki kemampuan penalaran dan pemahaman yang lebih terbatas. Tidak ada model yang menjamin jawaban benar untuk semua pertanyaan.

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
```
Restart KatsuUserbot setelah mengubah konfigurasi. Modul KatsuDroid otomatis terdeteksi oleh loader plugin.

## 6. Perintah Telegram

| Perintah | Fungsi |
|---|---|
| `.kd Halo, apa kabar?` | Percakapan dengan model lokal |
| `.katsudroid status` | Memeriksa konfigurasi dan health server |
| — | Tidak ada perintah reset karena riwayat percakapan memang tidak disimpan |

Prefix mengikuti konfigurasi prefix userbot Anda.

## Catatan privasi dan batasan

- Prompt dikirim dari modul ke `llama-server` di loopback VPS, bukan ke layanan AI cloud.
- Unduhan runtime/model membutuhkan internet; setelah file tersedia, inferensi dapat berjalan offline.
- Setiap pemanggilan `.kd` hanya mengirim system prompt dan pertanyaan saat ini. Tidak ada riwayat percakapan yang disimpan, dipulihkan, atau dicampurkan antarperintah.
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

Parameter generasi (batas token, temperature, top-p, penalti pengulangan, dan timeout) ditetapkan langsung di `katsudroid.py`, bukan melalui `.env`. KatsuDroid tidak melakukan pemeriksaan RAM otomatis dan tidak dapat menjamin model apa pun cocok untuk semua VPS. Gunakan model yang wajar untuk mesin tujuan dan context size server yang konservatif.