import asyncio
import os
import tempfile
from html import escape
from urllib.parse import urlparse

from yt_dlp import YoutubeDL

from PyroUbot import *


__MODULE__ = "ᴍᴇᴅɪᴀғɪʀᴇ"
__HELP__ = """
<blockquote><b>MediaFire downloader</b>
• <code>{0}mf [link MediaFire]</code>
• <code>{0}mediafire [link MediaFire]</code>

Mengunduh file publik menggunakan yt-dlp tanpa API perantara atau API key.
Batas ukuran file: 50 MB.
</blockquote>
"""


def _download_mediafire(url, folder):
    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 25,
        "retries": 2,
        "max_filesize": 50 * 1024 * 1024,
        "outtmpl": os.path.join(folder, "%(title).150B [%(id)s].%(ext)s"),
    }
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    files = [
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if not name.endswith((".part", ".ytdl", ".json"))
    ]
    if not files:
        raise RuntimeError("Tidak ada file yang berhasil diunduh.")
    path = max(files, key=os.path.getsize)
    if os.path.getsize(path) > 50 * 1024 * 1024:
        raise RuntimeError("Ukuran file melebihi batas 50 MB.")
    return path, info


@PY.UBOT("mediafire|mf")
async def mediafire_download(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Gunakan <code>.mf https://www.mediafire.com/file/...</code>.")

    url = message.command[1].strip()
    host = urlparse(url).hostname or ""
    if urlparse(url).scheme not in ("http", "https") or not (
        host == "mediafire.com" or host.endswith(".mediafire.com")
    ):
        return await message.reply_text("Tautan harus berasal dari MediaFire.")

    status = await message.reply_text("📥 Sedang mengambil file dari MediaFire...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_mediafire_") as folder:
            path, info = await asyncio.to_thread(_download_mediafire, url, folder)
            filename = os.path.basename(path)
            size = os.path.getsize(path) / (1024 * 1024)
            await client.send_document(
                message.chat.id,
                path,
                file_name=filename,
                caption=(
                    f"✅ <b>File berhasil diunduh</b>\n"
                    f"Nama: <code>{escape(filename)}</code>\n"
                    f"Ukuran: <b>{size:.2f} MB</b>"
                ),
                reply_to_message_id=message.id,
            )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Gagal mengunduh file. Pastikan tautan publik dan file tidak melebihi 50 MB. "
            f"Detail: <code>{escape(str(error)[:300])}</code>"
        )
