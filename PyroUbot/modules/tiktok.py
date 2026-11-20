import asyncio
import os
import tempfile
from urllib.parse import urlparse

from yt_dlp import YoutubeDL

from PyroUbot import *


__MODULE__ = "ᴛɪᴋᴛᴏᴋ"
__HELP__ = """
<blockquote><b>Downloader TikTok (yt-dlp)</b>
• <code>{0}tt [link]</code> — unduh video.
• <code>{0}tt video [link]</code> — unduh video.
• <code>{0}tt music [link]</code> — unduh audio jika tersedia.

Tidak menggunakan API downloader pihak ketiga atau API key.
</blockquote>
"""


def _download_tiktok(url, folder, mode):
    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 25,
        "retries": 2,
        "fragment_retries": 2,
        "max_filesize": 50 * 1024 * 1024,
        "outtmpl": os.path.join(folder, "%(id)s.%(ext)s"),
        "format": (
            "bestaudio[ext=m4a]/bestaudio"
            if mode == "audio"
            else "best[ext=mp4]/best"
        ),
    }
    if mode != "audio":
        options["merge_output_format"] = "mp4"

    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    allowed = (".mp4", ".m4v", ".mkv", ".webm", ".m4a", ".mp3", ".opus", ".ogg")
    files = [
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(allowed)
    ]
    if not files:
        raise RuntimeError("yt-dlp tidak menghasilkan berkas media yang dapat dikirim.")
    path = max(files, key=os.path.getsize)
    if os.path.getsize(path) > 50 * 1024 * 1024:
        raise RuntimeError("Ukuran media melebihi batas 50 MB untuk fitur ini.")
    return path, info


@PY.UBOT("tt|tiktok")
async def tiktok_handler(client, message):
    args = list(message.command[1:])
    if not args:
        return await message.reply_text("Gunakan <code>.tt [link TikTok]</code>.")

    mode = "video"
    if args[0].lower() in ("music", "audio"):
        mode, args = "audio", args[1:]
    elif args[0].lower() in ("video", "vidio"):
        args = args[1:]

    if not args:
        return await message.reply_text("Link TikTok belum diberikan.")

    url = args[0].strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not (
        parsed.hostname == "tiktok.com"
        or (parsed.hostname and parsed.hostname.endswith(".tiktok.com"))
    ):
        return await message.reply_text("Tautan harus berasal dari TikTok.")

    status = await message.reply_text("⬇️ Sedang mengambil media TikTok...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_tiktok_") as folder:
            path, info = await asyncio.to_thread(_download_tiktok, url, folder, mode)
            title = (info.get("title") or "TikTok")[:180]
            if mode == "audio":
                await client.send_audio(
                    message.chat.id,
                    path,
                    title=title,
                    performer=(info.get("uploader") or "TikTok")[:80],
                    reply_to_message_id=message.id,
                )
            else:
                await client.send_video(
                    message.chat.id,
                    path,
                    caption=f"🎬 <b>{title}</b>",
                    supports_streaming=True,
                    reply_to_message_id=message.id,
                )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Gagal mengunduh media. Pastikan konten bersifat publik dan tautannya benar. "
            f"Detail: <code>{str(error)[:350]}</code>"
        )
