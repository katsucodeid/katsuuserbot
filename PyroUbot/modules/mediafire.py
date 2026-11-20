import os
import tempfile
from html import escape
from urllib.parse import urlparse

import aiohttp
import aiofiles
from bs4 import BeautifulSoup

from PyroUbot import *


__MODULE__ = "ᴍᴇᴅɪᴀғɪʀᴇ"
__HELP__ = """
<blockquote><b>MediaFire downloader</b>
• <code>{0}mf [link MediaFire]</code>
• <code>{0}mediafire [link MediaFire]</code>

Mengambil tautan unduhan langsung dari halaman publik MediaFire.
Tidak memakai API downloader pihak ketiga atau API key. Batas file 50 MB.
</blockquote>
"""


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

    status = await message.reply_text("📥 Membaca halaman MediaFire...")
    timeout = aiohttp.ClientTimeout(total=60)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
    }

    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(url, allow_redirects=True) as response:
                response.raise_for_status()
                html = await response.text()

            soup = BeautifulSoup(html, "html.parser")
            button = soup.select_one("#downloadButton")
            direct_url = button.get("href") if button else None
            if not direct_url or not direct_url.startswith(("https://", "http://")):
                raise RuntimeError(
                    "Tautan unduhan langsung tidak ditemukan. File mungkin privat, dihapus, atau halaman MediaFire berubah."
                )
            direct_host = urlparse(direct_url).hostname or ""
            if not (direct_host == "mediafire.com" or direct_host.endswith(".mediafire.com")):
                raise RuntimeError("Host unduhan tidak sesuai dengan domain MediaFire.")

            with tempfile.TemporaryDirectory(prefix="katsu_mediafire_") as folder:
                filename = button.get_text(" ", strip=True) or "mediafire_file"
                async with session.get(direct_url, allow_redirects=True) as download:
                    download.raise_for_status()
                    length = download.headers.get("Content-Length")
                    if length and int(length) > 50 * 1024 * 1024:
                        raise RuntimeError("Ukuran file melebihi batas 50 MB.")
                    content_type = download.headers.get("Content-Type", "")
                    if "text/html" in content_type.lower():
                        raise RuntimeError("MediaFire mengembalikan halaman HTML, bukan file unduhan.")

                    file_path = os.path.join(folder, "downloaded_file")
                    total = 0
                    async with aiofiles.open(file_path, "wb") as output:
                        async for chunk in download.content.iter_chunked(64 * 1024):
                            total += len(chunk)
                            if total > 50 * 1024 * 1024:
                                raise RuntimeError("Ukuran file melebihi batas 50 MB.")
                            await output.write(chunk)

                if total == 0:
                    raise RuntimeError("File yang diunduh kosong.")

                disposition = download.headers.get("Content-Disposition", "")
                if "filename=" in disposition:
                    filename = disposition.split("filename=", 1)[1].strip().strip('"')
                if not filename or filename == "mediafire_file":
                    filename = "mediafire_file"
                size = total / (1024 * 1024)
                await client.send_document(
                    message.chat.id,
                    file_path,
                    file_name=filename[:180],
                    caption=(
                        "✅ <b>File berhasil diunduh dari MediaFire</b>\n"
                        f"Nama: <code>{escape(filename[:180])}</code>\n"
                        f"Ukuran: <b>{size:.2f} MB</b>"
                    ),
                    reply_to_message_id=message.id,
                )

        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Gagal mengunduh file. Pastikan tautan publik dan ukuran di bawah 50 MB. "
            f"Detail: <code>{escape(str(error)[:300])}</code>"
        )
