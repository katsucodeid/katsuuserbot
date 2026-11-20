from html import escape
from urllib.parse import quote

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴡɪᴋɪᴘᴇᴅɪᴀ"
__HELP__ = """
<blockquote><b>Wikipedia</b>
• <code>{0}wiki [topik]</code>
• <code>{0}wikipedia [topik]</code>

Mencari ringkasan dari Wikipedia bahasa Indonesia.
</blockquote>
"""


async def wikipedia(query):
    timeout = aiohttp.ClientTimeout(total=18)
    headers = {"User-Agent": "KatsuUserbot/1.0 (Wikipedia summary reader)"}
    async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
        search_url = "https://id.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query[:180],
            "srlimit": 1,
            "format": "json",
            "utf8": 1,
        }
        async with session.get(search_url, params=params) as response:
            response.raise_for_status()
            search_data = await response.json()

        hits = search_data.get("query", {}).get("search", [])
        if not hits:
            return None

        title = hits[0].get("title")
        summary_url = (
            "https://id.wikipedia.org/api/rest_v1/page/summary/"
            + quote(title.replace(" ", "_"), safe="_()")
        )
        async with session.get(summary_url) as response:
            if response.status == 404:
                return None
            response.raise_for_status()
            data = await response.json()

        return {
            "title": data.get("title") or title,
            "extract": data.get("extract") or "Ringkasan tidak tersedia.",
            "url": data.get("content_urls", {}).get("desktop", {}).get(
                "page", "https://id.wikipedia.org/"
            ),
            "thumbnail": data.get("thumbnail", {}).get("source"),
        }


@PY.UBOT("wiki|wikipedia")
async def wiki_handler(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.wiki sejarah Indonesia</code>"
        )

    query = " ".join(message.command[1:]).strip()
    status = await message.reply_text("📚 Sedang mencari di Wikipedia...")

    try:
        result = await wikipedia(query)
        if not result:
            return await status.edit_text("Topik tidak ditemukan di Wikipedia bahasa Indonesia.")

        title = escape(result["title"])
        extract = escape(result["extract"][:3300])
        url = escape(result["url"], quote=True)
        text = (
            f"📚 <b>{title}</b>\n\n{extract}\n\n"
            f'<a href="{url}">Baca selengkapnya di Wikipedia</a>'
        )
        if result.get("thumbnail"):
            await status.delete()
            await client.send_photo(
                message.chat.id,
                photo=result["thumbnail"],
                caption=text[:1000],
                reply_to_message_id=message.id,
            )
        else:
            await status.edit_text(text, disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            f"❌ Tidak dapat mengambil artikel Wikipedia: {escape(str(error)[:300])}"
        )
