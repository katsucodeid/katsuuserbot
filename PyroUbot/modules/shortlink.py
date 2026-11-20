from html import escape
from urllib.parse import urlparse

import aiohttp

from PyroUbot import *


__MODULE__ = "sʜᴏʀᴛ ʟɪɴᴋ"
__HELP__ = """
<blockquote><b>Short link</b>
• <code>{0}tinyurl [url]</code>
• <code>{0}bitly [url]</code>

Kedua perintah menggunakan layanan is.gd gratis tanpa API key.
</blockquote>
"""


async def shorten_url(message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.tinyurl https://example.com/halaman</code>"
        )

    url = message.command[1].strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return await message.reply_text("Masukkan URL lengkap yang diawali http:// atau https://.")

    status = await message.reply_text("🔗 Sedang memperpendek tautan...")
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                "https://is.gd/create.php",
                params={"format": "simple", "url": url},
            ) as response:
                body = (await response.text()).strip()
                if response.status != 200 or not body.startswith("https://is.gd/"):
                    raise RuntimeError(body[:250] or f"HTTP {response.status}")

        await status.edit_text(
            "✅ <b>Tautan berhasil diperpendek.</b>\n"
            f"<code>{escape(body)}</code>"
        )
    except Exception as error:
        await status.edit_text(
            f"❌ Gagal memperpendek tautan: <code>{escape(str(error)[:300])}</code>"
        )


@PY.UBOT("tinyurl|cuttly")
async def tinyurl(client, message):
    await shorten_url(message)


@PY.UBOT("bitly")
async def bitly(client, message):
    await shorten_url(message)
