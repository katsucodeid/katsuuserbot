import asyncio
import ipaddress
import socket
from html import escape
from urllib.parse import urljoin, urlparse

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴄᴇᴋ ʀᴇᴅɪʀᴇᴄᴛ"
__HELP__ = """
<blockquote><b>Cek Redirect URL</b>
Perintah: <code>{0}redirect [url]</code>
Memeriksa rantai redirect langsung tanpa API pihak ketiga.
</blockquote>
"""


async def ensure_public_host(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL harus menggunakan http atau https.")

    host = parsed.hostname
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        loop = asyncio.get_running_loop()
        infos = await loop.getaddrinfo(
            host, parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )
        addresses = [ipaddress.ip_address(info[4][0]) for info in infos]

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("URL menuju alamat IP non-publik dan ditolak demi keamanan.")


@PY.UBOT("redirect")
async def check_redirect(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.redirect https://tinyurl.com/example</code>"
        )

    current = message.command[1].strip()
    status = await message.reply_text("🔎 Memeriksa rantai redirect...")
    timeout = aiohttp.ClientTimeout(total=20)
    headers = {"User-Agent": "KatsuUserbot/1.0", "Range": "bytes=0-0"}
    hops = []

    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            for index in range(10):
                await ensure_public_host(current)
                async with session.head(current, allow_redirects=False) as response:
                    code = response.status
                    location = response.headers.get("Location")

                if code in (403, 405, 501):
                    async with session.get(current, allow_redirects=False) as response:
                        code = response.status
                        location = response.headers.get("Location")

                hops.append((current, code))
                if code in (301, 302, 303, 307, 308) and location:
                    current = urljoin(current, location)
                    continue
                break
            else:
                raise RuntimeError("Melebihi batas 10 redirect.")

        lines = ["🔗 <b>RANTAI REDIRECT</b>"]
        for index, (target, code) in enumerate(hops, 1):
            lines.append(
                f"\n{index}. HTTP <code>{code}</code>\n<code>{escape(target[:500])}</code>"
            )
        lines.append(f"\n<b>URL akhir:</b>\n<code>{escape(current[:900])}</code>")
        await status.edit_text("\n".join(lines), disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            f"❌ Tidak dapat memeriksa URL: <code>{escape(str(error)[:300])}</code>"
        )
