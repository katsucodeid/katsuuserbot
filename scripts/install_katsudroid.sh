#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "Installer ini ditujukan untuk VPS Linux." >&2
  exit 1
fi
if [[ "$(uname -m)" != "x86_64" && "$(uname -m)" != "aarch64" ]]; then
  echo "Arsitektur tidak dikenali: $(uname -m). Pasang llama.cpp secara manual." >&2
  exit 1
fi

RAM_KB="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
RAM_GB="$((RAM_KB / 1024 / 1024))"
DISK_GB="$(df -Pk . | awk 'NR==2 {print int($4/1024/1024)}')"
echo "Deteksi VPS: $(uname -m), RAM ${RAM_GB} GB, ruang kosong ${DISK_GB} GB"

if [[ "$RAM_GB" -lt 8 ]]; then
  echo "RAM di bawah rekomendasi 8 GB untuk model 3B. Installer dihentikan agar VPS tidak kehabisan memori."
  echo "Periksa RAM VPS atau siapkan model yang lebih kecil sebelum instalasi."
  exit 2
fi
if [[ "$DISK_GB" -lt 4 ]]; then
  echo "Diperlukan setidaknya 4 GB ruang kosong untuk model dan cache." >&2
  exit 2
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "curl wajib tersedia. Instal curl lalu jalankan ulang." >&2
  exit 1
fi

echo "Memasang llama.cpp CLI resmi..."
curl -LsSf https://llama.app/install.sh | sh
if ! command -v llama >/dev/null 2>&1; then
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
if ! command -v llama >/dev/null 2>&1; then
  echo "Perintah llama belum ditemukan di PATH. Buka shell baru atau periksa instalasi." >&2
  exit 1
fi

echo
echo "Instalasi runtime selesai."
echo "Untuk mengunduh model dan menjalankan server lokal:"
echo "  bash scripts/run_katsudroid.sh"
echo "Unduhan model pertama sekitar 1.8 GB dan membutuhkan internet."
echo "Setelah model tersimpan, inferensi berjalan lokal tanpa API AI cloud."
