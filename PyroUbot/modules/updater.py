import asyncio
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from PyroUbot import *


__MODULE__ = "updater"
__HELP__ = """
<blockquote><b>『 UPDATER KATSU 』</b>

• <code>{0}gitpull</code> — mengambil pembaruan dari GitHub dan memulai ulang bot.
• <code>{0}update</code> — alias untuk gitpull.
• <code>/gitpull</code> atau <code>/update</code> — tersedia melalui bot utama untuk owner.

Setelah bot berhasil aktif kembali, Katsu akan mengirim pemberitahuan ke chat yang menjalankan perintah.
</blockquote>
"""

NOTICE_FILE = Path(__file__).resolve().parents[2] / ".katsu_restart_notice.json"


def _save_restart_notice(payload):
    NOTICE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(
        prefix=".katsu_restart_", suffix=".tmp", dir=str(NOTICE_FILE.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, NOTICE_FILE)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


async def ngentod(client, message):
    before = await asyncio.create_subprocess_exec(
        "git", "rev-parse", "HEAD",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    before_out, _ = await before.communicate()
    if before.returncode != 0:
        return await message.reply_text("❌ Tidak dapat membaca commit Git saat ini.")

    process = await asyncio.create_subprocess_exec(
        "git", "pull", "--ff-only",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    output, _ = await process.communicate()
    output_text = output.decode("utf-8", errors="replace").strip()

    if process.returncode != 0:
        detail = output_text[-3000:] or "Git pull gagal tanpa detail keluaran."
        return await message.reply_text(
            "❌ <b>Pembaruan gagal.</b> Bot tidak akan direstart.\n\n"
            f"<pre>{escape(detail)}</pre>"
        )

    after = await asyncio.create_subprocess_exec(
        "git", "rev-parse", "HEAD",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    after_out, _ = await after.communicate()
    if after.returncode != 0:
        return await message.reply_text(
            "⚠️ Git pull selesai, tetapi commit terbaru tidak dapat diverifikasi. Bot tidak direstart."
        )

    old_sha = before_out.decode().strip()
    new_sha = after_out.decode().strip()
    if old_sha == new_sha:
        return await message.reply_text(
            "✅ Repository sudah paling baru. Tidak ada perubahan dan bot tetap berjalan."
        )

    is_main_bot = client is bot
    sender = message.from_user
    payload = {
        "client_kind": "bot" if is_main_bot else "ubot",
        "client_id": int(client.me.id),
        "chat_id": int(message.chat.id),
        "user_id": int(sender.id) if sender else None,
        "old_sha": old_sha,
        "new_sha": new_sha,
        "output": output_text[-1800:],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _save_restart_notice(payload)

    await message.reply_text(
        "✅ <b>Pembaruan berhasil diterapkan.</b>\n"
        f"<code>{old_sha[:10]}</code> → <code>{new_sha[:10]}</code>\n"
        "Bot sedang dimulai ulang. Aku akan mengirim pemberitahuan lagi setelah berhasil aktif."
    )
    await asyncio.sleep(1.2)
    os.execl(sys.executable, sys.executable, "-m", "PyroUbot")


@PY.BOT("gitpull")
@PY.OWNER
async def bot_gitpull(client, message):
    await ngentod(client, message)


@PY.BOT("update")
@PY.OWNER
async def bot_update(client, message):
    await ngentod(client, message)


@PY.UBOT("gitpull")
@PY.OWNER
async def ubot_gitpull(client, message):
    await ngentod(client, message)


@PY.UBOT("update")
@PY.OWNER
async def ubot_update(client, message):
    await ngentod(client, message)
