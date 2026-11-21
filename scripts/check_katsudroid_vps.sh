#!/usr/bin/env bash
set -euo pipefail

if [[ ! -r /proc/meminfo ]]; then
  echo "Tidak dapat membaca /proc/meminfo. Jalankan pada VPS Linux."
  exit 1
fi

read_kb() {
  awk -v key="$1" '$1 == key ":" {print $2; exit}' /proc/meminfo
}

TOTAL_KB="$(read_kb MemTotal)"
AVAILABLE_KB="$(read_kb MemAvailable)"
TOTAL_GB="$(awk -v n="$TOTAL_KB" 'BEGIN {printf "%.1f", n/1048576}')"
AVAILABLE_GB="$(awk -v n="$AVAILABLE_KB" 'BEGIN {printf "%.1f", n/1048576}')"
CORES="$(nproc 2>/dev/null || echo unknown)"
ARCH="$(uname -m)"
DISK_GB="$(df -Pk "$HOME" | awk 'NR==2 {printf "%.1f", $4/1048576}')"

echo "=== Pemeriksaan VPS untuk KatsuDroid V.0.0.1 ==="
echo "Arsitektur CPU : $ARCH"
echo "Core CPU       : $CORES"
echo "RAM total      : $TOTAL_GB GiB"
echo "RAM tersedia   : $AVAILABLE_GB GiB"
echo "Disk kosong    : $DISK_GB GiB"
echo

awk -v available="$AVAILABLE_KB" 'BEGIN {
  if (available >= 10485760) {
    print "Rekomendasi awal: model 7B–8B Q4 (tetap cek kebutuhan model dan layanan lain)."
    print "SOVIA AI 3B juga dapat berjalan dengan ruang lebih lega."
  } else if (available >= 6291456) {
    print "Rekomendasi awal: model 3B Q4, konteks 2.048."
    print "SOVIA AI 3B Q4_K_M adalah kandidat untuk Bahasa Indonesia."
  } else if (available >= 3145728) {
    print "Rekomendasi awal: model 1B–1.5B Q4, konteks 1.024–2.048."
    print "Kualitas penalaran dan pemahaman percakapan akan lebih terbatas."
  } else {
    print "RAM tersedia terlalu rendah untuk menyarankan model percakapan dengan aman."
    print "Hentikan dulu pemasangan model; pertimbangkan VPS dengan RAM lebih besar."
  }
}'
echo
echo "Catatan: angka RAM tersedia dapat berubah. Sisakan memori untuk OS, MongoDB,"
echo "KatsuUserbot, dan KV cache. Ukuran file GGUF bukan kebutuhan RAM keseluruhan."
