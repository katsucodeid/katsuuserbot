from html import escape
from urllib.parse import urlparse

import aiohttp
from bs4 import BeautifulSoup

from PyroUbot import *


__MODULE__ = "sᴘᴏᴛɪғʏ"
__HELP__ = """
<blockquote><b>Spotify search</b>
• <code>{0}spotify [judul lagu]</code>
• <code>{0}spotify [tautan Spotify]</code>

Mencari lagu dan membuka halaman resmi Spotify. Tidak mengunduh atau membagikan file musik berhak cipta.
</blockquote>
"""


async def find_spotify_track(query, session):
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
    }
    async with session.get(
        "https://html.duckduckgo.com/html/",
        params={"q": f"site:open.spotify.com/track {query}", "kl": "id-id"},
        headers=headers,
    ) as response:
        if response.status != 200:
            raise RuntimeError(f"Pencarian lagu merespons HTTP {response.status}.")
        html = await response.text()

    soup = BeautifulSoup(html, "html.parser")
    for anchor in soup.select("a.result__a"):
        href = anchor.get("href", "")
        parsed = urlparse(href)
        if (parsed.hostname == "open.spotify.com" or (parsed.hostname and parsed.hostname.endswith(".spotify.com"))) and "/track/" in parsed.path:
            return href.split("?")[0]
    return None


@PY.UBOT("spotify")
async def spotify_search(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Gunakan <code>.spotify judul lagu</code> atau kirim tautan Spotify."
        )

    query = " ".join(message.command[1:]).strip()
    status = await message.reply_text("🎧 Sedang mencari lagu di Spotify...")
    timeout = aiohttp.ClientTimeout(total=18)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            parsed = urlparse(query)
            if parsed.scheme in ("http", "https") and parsed.hostname == "open.spotify.com":
                track_url = query
            else:
                track_url = await find_spotify_track(query, session)

            if not track_url:
                return await status.edit_text(
                    "Lagu tidak ditemukan. Coba judul dan nama artis yang lebih spesifik."
                )

            async with session.get(
                "https://open.spotify.com/oembed",
                params={"url": track_url},
            ) as response:
                if response.status != 200:
                    raise RuntimeError(f"Spotify oEmbed merespons HTTP {response.status}.")
                data = await response.json()

        title = escape(data.get("title") or query)
        provider = escape(data.get("provider_name") or "Spotify")
        track_url = escape(track_url, quote=True)
        await status.edit_text(
            f"🎵 <b>{title}</b>\n"
            f"Platform: {provider}\n\n"
            f'<a href="{track_url}">Buka lagu di Spotify</a>\n\n'
            "<i>Catatan: fitur ini menampilkan metadata dan tautan resmi, bukan mengunduh audio.</i>",
            disable_web_page_preview=False,
        )
    except Exception as error:
        await status.edit_text(
            f"❌ Tidak dapat mencari lagu sekarang: <code>{escape(str(error)[:300])}</code>"
        )
