#!/usr/bin/env bash
set -euo pipefail
ROOT="${HOME}/.local/opt/katsudroid"
BIN="${HOME}/.local/bin"
SRC="${ROOT}/llama.cpp"
if ! command -v apt-get >/dev/null 2>&1; then
  echo "Installer ini mendukung VPS Debian/Ubuntu (apt)." >&2
  exit 1
fi
echo "== KatsuDroid V.0.0.1: pemeriksaan VPS =="
free -h 2>/dev/null || true
echo "CPU: $(nproc 2>/dev/null || echo unknown) core"
df -h "${HOME}" | tail -n 1
if [ "$(id -u)" -eq 0 ]; then
  SUDO=""
else
  SUDO="sudo"
fi
$SUDO apt-get update
$SUDO apt-get install -y build-essential cmake git libcurl4-openssl-dev
mkdir -p "${ROOT}" "${BIN}" "${HOME}/katsudroid/models"
if [ ! -d "${SRC}/.git" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "${SRC}"
else
  git -C "${SRC}" pull --ff-only
fi
cmake -S "${SRC}" -B "${SRC}/build" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON
cmake --build "${SRC}/build" --config Release --target llama-server -j"$(nproc)"
install -m 0755 "${SRC}/build/bin/llama-server" "${BIN}/llama-server"
cat <<EOF

Runtime berhasil dibangun.
Binary: ${BIN}/llama-server
Folder model: ${HOME}/katsudroid/models

Tambahkan ke PATH jika perlu:
  export PATH="$HOME/.local/bin:$PATH"

PENTING:
1. Pilih model GGUF Instruct sesuai RAM VPS dan letakkan di folder models.
2. Isi KATSU_MODEL_PATH pada .env dengan path absolut file GGUF.
3. Jalankan server hanya pada loopback:
   llama-server -m "/path/ke/model.gguf" --host 127.0.0.1 --port 8081 -c 2048 -np 1
4. Atur KATSU_LLM_URL=http://127.0.0.1:8081 lalu restart KatsuUserbot.
Model tidak diunduh otomatis. Periksa RAM dan ruang disk sebelum memilihnya.
EOF
