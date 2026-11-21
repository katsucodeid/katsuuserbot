#!/usr/bin/env bash
set -euo pipefail

MODEL="${KATSU_DROID_MODEL:-soviaai212/SOVIA-AI-3B:Q4_K_M}"
HOST="${KATSU_DROID_HOST:-127.0.0.1}"
PORT="${KATSU_DROID_PORT:-8080}"
CTX="${KATSU_DROID_CTX_SIZE:-2048}"
THREADS="${KATSU_DROID_THREADS:-0}"

if ! command -v llama >/dev/null 2>&1; then
  echo "llama.cpp CLI belum terpasang. Jalankan scripts/install_katsudroid.sh terlebih dahulu." >&2
  exit 1
fi

RAM_KB="$(awk '/MemTotal/ {print $2}' /proc/meminfo 2>/dev/null || echo 0)"
RAM_GB="$((RAM_KB / 1024 / 1024))"
if [ "$RAM_GB" -lt 8 ]; then
  echo "PERINGATAN: RAM terdeteksi sekitar ${RAM_GB} GB. Model SOVIA AI 3B merekomendasikan minimal 8 GB." >&2
  echo "Proses bisa gagal atau membuat VPS kehabisan memori. Gunakan VPS dengan RAM lebih besar." >&2
fi

ARGS=(serve -hf "$MODEL" --host "$HOST" --port "$PORT" -c "$CTX" -np 1)
if [ "$THREADS" -gt 0 ]; then ARGS+=(--threads "$THREADS"); fi
exec llama "${ARGS[@]}"
