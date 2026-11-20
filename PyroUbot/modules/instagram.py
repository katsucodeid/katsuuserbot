import asyncio
import os
import tempfile
from urllib.parse import urlparse

from yt_dlp import YoutubeDL

from PyroUbot import *


__MODULE__ = "ɪɴsᴛᴀɢʀᴀᴍ"
__HELP__ = """
<blockquote><b>Instagram downloader</b>
• <code>{0}ig [link Instagram]</code> — unduh Reel atau video postingan publik.

Menggunakan yt-dlp lokal tanpa API downloader pihak ketiga.
Konten privat, terbatas usia, atau yang meminta login mungkin tidak dapat diunduh.
</blockquote>
"""


def _download_instagram(url, folder):
    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 25,
        "retries": 2,
        "max_filesize": 50 * 1024 * 1024,
        "outtmpl": os.path.join(folder, "%(id)s.%(ext)s"),
        "format": "best[ext=mp4]/best",
        "merge_output_format": "mp4",
    }
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    allowed = (".mp4", ".m4v", ".mkv", ".webm")
    files = [
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(allowed)
    ]
    if not files:
        raise RuntimeError("Tidak ada berkas video yang berhasil diunduh.")
    path = max(files, key=os.path.getsize)
    if os.path.getsize(path) > 50 * 1024 * 1024:
        raise RuntimeError("Ukuran video melebihi batas 50 MB untuk fitur ini.")
    return path, info


@PY.UBOT("ig")
async def instagram_downloader(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Gunakan <code>.ig [link Reel/postingan]</code>.")

    url = message.command[1].strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not (
        parsed.hostname == "instagram.com"
        or (parsed.hostname and parsed.hostname.endswith(".instagram.com"))
        or parsed.hostname == "instagr.am"
    ):
        return await message.reply_text("Tautan harus berasal dari Instagram.")

    status = await message.reply_text("⬇️ Sedang mengambil video Instagram...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_instagram_") as folder:
            path, info = await asyncio.to_thread(_download_instagram, url, folder)
            title = (info.get("title") or "Instagram video")[:180]
            await client.send_video(
                message.chat.id,
                path,
                caption=f"📹 <b>{title}</b>",
                supports_streaming=True,
                reply_to_message_id=message.id,
            )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Gagal mengunduh konten. Pastikan Reel/postingan bersifat publik. "
            "Jika Instagram meminta login, fitur ini tidak dapat melewati pembatasan tersebut. "
            f"Detail: <code>{str(error)[:300]}</code>"
        )
