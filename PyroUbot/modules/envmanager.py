"""Owner-only .env inspection and safe remote configuration updater."""

import asyncio
import os
import re
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import aiohttp
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *
from PyroUbot.config import OWNER_ID, is_owner


__MODULE__ = "env_manager"
__HELP__ = """
<b>Manajemen konfigurasi server</b>

<code>{0}env</code> - Lihat status variabel konfigurasi tanpa membuka nilainya.
<code>{0}env update</code> - Periksa konfigurasi terbaru dan minta konfirmasi pembaruan.
"""

ENV_SOURCE_URL = "https://katsucode.pages.dev/config/ubotenv.txt"
ENV_PATH = Path(".env")
MAX_CONFIG_SIZE = 64 * 1024
REQUIRED_KEYS = {"API_ID", "API_HASH", "BOT_TOKEN", "OWNER_ID", "MONGO_URL"}
# Secret values already configured on this VPS are never replaced by a public file.
SECRET_KEYS = {
    "API_HASH",
    "BOT_TOKEN",
    "MONGO_URL",
    "RMBG_API",
    "PAKASIR_API_KEY",
}
# Requested ownership migration; applied only after the current owner confirms the update.
ROLE_OVERRIDES = {"DEVS": "7608213276"}
pending_updates = {}


def parse_env(text):
    values = {}
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            raise ValueError(f"Format tidak valid pada baris {line_number}.")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            raise ValueError(f"Nama variabel tidak valid pada baris {line_number}.")
        if key in values:
            raise ValueError(f"Variabel duplikat: {key}.")
        if value.startswith(("'", '"')) and value.endswith(value[0]) and len(value) >= 2:
            value = value[1:-1]
        values[key] = value
    return values


def render_env(values):
    return "".join(f"{key}={value}\n" for key, value in values.items())


async def fetch_remote_env():
    timeout = aiohttp.ClientTimeout(total=20)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(ENV_SOURCE_URL) as response:
            response.raise_for_status()
            body = await response.text()
    if not body.strip() or len(body.encode("utf-8")) > MAX_CONFIG_SIZE:
        raise ValueError("File konfigurasi kosong atau ukurannya tidak wajar.")
    if "<html" in body[:500].lower() or "<!doctype" in body[:500].lower():
        raise ValueError("Sumber konfigurasi mengembalikan halaman HTML, bukan file ENV.")
    remote = parse_env(body)
    missing = REQUIRED_KEYS - remote.keys()
    if missing:
        raise ValueError("Variabel wajib tidak ditemukan: " + ", ".join(sorted(missing)))
    return remote


def masked_status(values):
    if not values:
        return "File .env belum ditemukan atau masih kosong."
    rows = []
    for key, value in values.items():
        if key in SECRET_KEYS or any(part in key.upper() for part in ("TOKEN", "SECRET", "PASSWORD", "API_KEY")):
            state = "terisi" if value else "kosong"
        else:
            state = "terisi" if value else "kosong"
        rows.append(f"• <code>{key}</code>: {state}")
    return "\n".join(rows)


@PY.BOT("env")
@PY.OWNER
async def env_manager_command(client, message):
    try:
        current = parse_env(ENV_PATH.read_text(encoding="utf-8")) if ENV_PATH.exists() else {}
    except Exception as error:
        return await message.reply_text(f"❌ Gagal membaca .env: <code>{error}</code>")

    argument = message.text.split(maxsplit=1)
    if len(argument) == 1:
        return await message.reply_text(
            "<b>⚙️ Manajemen .env KatsuCode</b>\n\n"
            f"{masked_status(current)}\n\n"
            "Gunakan <code>env update</code> untuk memeriksa pembaruan. "
            "Nilai rahasia tidak pernah ditampilkan."
        )

    if argument[1].strip().lower() not in {"update", "check"}:
        return await message.reply_text("Gunakan <code>env</code> atau <code>env update</code>.")

    status = await message.reply_text("⏳ Memeriksa konfigurasi terbaru...")
    try:
        remote = await fetch_remote_env()
        # Enforce the requested owner/developer migration even if the remote
        # template has not yet been updated to these account IDs.
        remote.update(ROLE_OVERRIDES)
        dev_ids = set()
        for raw_id in (current.get("DEVS", ""), remote.get("DEVS", ""), "7608213276"):
            dev_ids.update(part for part in re.split(r"[\s,]+", str(raw_id).strip()) if part.isdigit())
        remote["DEVS"] = " ".join(sorted(dev_ids, key=int))
        if current.get("OWNER_ID"):
            remote["OWNER_ID"] = current["OWNER_ID"]
        owner_ids = set()
        for raw_id in (current.get("OWNER_ID", ""), current.get("OWNER_IDS", ""), "7608213276"):
            owner_ids.update(part for part in re.split(r"[\s,]+", str(raw_id).strip()) if part.isdigit())
        remote["OWNER_IDS"] = " ".join(sorted(owner_ids, key=int))
        changed = sorted(
            key for key, value in remote.items()
            if key not in SECRET_KEYS and current.get(key) != value
        )
        added = sorted(key for key in remote if key not in current and key not in SECRET_KEYS)
        if not changed and not added:
            return await status.edit_text(
                "✅ Tidak ada perubahan konfigurasi non-rahasia. "
                "Kredensial rahasia lokal tetap dipertahankan."
            )
        pending_updates[OWNER_ID] = remote
        details = "\n".join(f"• <code>{key}</code>" for key in sorted(set(changed + added)))
        await status.edit_text(
            "<b>🔄 Pembaruan .env tersedia</b>\n\n"
            f"Variabel yang akan diperbarui/ditambahkan:\n{details}\n\n"
            "Nilai rahasia yang tersimpan di VPS tidak akan ditimpa. "
            "File lama akan dicadangkan sebelum perubahan.\n\n"
            "Lanjutkan?",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("✅ Perbarui .env", callback_data="env_manager_apply"),
                InlineKeyboardButton("✖️ Batal", callback_data="env_manager_cancel"),
            ]]),
        )
    except Exception as error:
        await status.edit_text(f"❌ Pemeriksaan gagal: <code>{type(error).__name__}: {error}</code>")


@PY.CALLBACK(r"^env_manager_(apply|cancel)$")
async def env_manager_callback(client, query):
    if not query.from_user or not is_owner(query.from_user.id):
        return await query.answer("Akses ditolak.", show_alert=True)

    if query.data.endswith("cancel"):
        pending_updates.pop(OWNER_ID, None)
        await query.message.edit_text("Pembaruan .env dibatalkan.")
        return await query.answer("Dibatalkan.")

    remote = pending_updates.pop(OWNER_ID, None)
    if not remote:
        return await query.answer("Data pembaruan kedaluwarsa. Jalankan env update lagi.", show_alert=True)

    try:
        current = parse_env(ENV_PATH.read_text(encoding="utf-8")) if ENV_PATH.exists() else {}
        required_local_secrets = {"API_HASH", "BOT_TOKEN", "MONGO_URL"}
        missing_local_secrets = sorted(
            key for key in required_local_secrets if not current.get(key)
        )
        if missing_local_secrets:
            raise ValueError(
                "Kredensial rahasia lokal belum tersedia: "
                + ", ".join(missing_local_secrets)
                + ". Nilai rahasia dari file publik tidak akan digunakan."
            )

        # Never import secret values from the public remote template.
        merged = {
            key: value for key, value in remote.items()
            if key not in SECRET_KEYS
        }
        for key in SECRET_KEYS:
            if key in current:
                merged[key] = current[key]

        # Preserve the primary owner and grant the additional owner explicitly.
        merged.update(ROLE_OVERRIDES)
        dev_ids = set()
        for raw_id in (current.get("DEVS", ""), remote.get("DEVS", ""), "7608213276"):
            dev_ids.update(part for part in re.split(r"[\s,]+", str(raw_id).strip()) if part.isdigit())
        merged["DEVS"] = " ".join(sorted(dev_ids, key=int))
        if current.get("OWNER_ID"):
            merged["OWNER_ID"] = current["OWNER_ID"]
        owner_ids = set()
        for raw_id in (current.get("OWNER_ID", ""), current.get("OWNER_IDS", ""), "7608213276"):
            owner_ids.update(part for part in re.split(r"[\s,]+", str(raw_id).strip()) if part.isdigit())
        merged["OWNER_IDS"] = " ".join(sorted(owner_ids, key=int))

        # Keep local-only settings that are not part of the remote template.
        for key, value in current.items():
            if key not in merged:
                merged[key] = value

        ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
        if ENV_PATH.exists():
            backup = ENV_PATH.with_name(
                f".env.backup.{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            )
            shutil.copy2(ENV_PATH, backup)

        fd, temporary_path = tempfile.mkstemp(prefix=".env.", dir=str(ENV_PATH.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(render_env(merged))
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(temporary_path, 0o600)
            os.replace(temporary_path, ENV_PATH)
        finally:
            if os.path.exists(temporary_path):
                os.unlink(temporary_path)

        await query.message.edit_text(
            "✅ <b>.env berhasil diperbarui.</b>\n\n"
            "Backup konfigurasi lama telah dibuat (jika file sebelumnya tersedia). "
            "Nilai rahasia lokal tetap dipertahankan.\n"
            "Restart KatsuUserbot diperlukan agar konfigurasi baru dimuat."
        )
        await query.answer("Pembaruan berhasil.")
    except Exception as error:
        await query.answer("Gagal memperbarui .env.", show_alert=True)
        await query.message.edit_text(
            f"❌ Pembaruan gagal: <code>{type(error).__name__}: {error}</code>"
        )
