import random
from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴄᴇᴄᴀɴ"
__HELP__ = """
<blockquote><b>Galeri foto acak</b>
Perintah: <code>{0}cecan [kategori]</code>

Kategori: indonesia, china, thailand, vietnam, malaysia, japan, korea, waifu, neko, shinobu, hubble.
Foto umum memakai Wikimedia Commons; anime SFW memakai NEKOSBEST.
Tidak menggunakan API key.
</blockquote>
"""

COUNTRIES = {
    "indonesia": "women people Indonesia",
    "china": "women people China",
    "thailand": "women people Thailand",
    "vietnam": "women people Vietnam",
    "malaysia": "women people Malaysia",
    "japan": "women people Japan",
    "korea": "women people South Korea",
    "hubble": "Hubble Space Telescope",
}
ANIME_CATEGORIES = {"waifu", "neko", "shinobu"}


async def fetch_commons_image(query, session):
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 1280,
        "format": "json",
    }
    async with session.get(
        "https://commons.wikimedia.org/w/api.php",
        params=params,
        headers={"User-Agent": "KatsuUserbot/1.0 (https://github.com/katsucodeid)"},
    ) as response:
        response.raise_for_status()
        payload = await response.json()

    pages = payload.get("query", {}).get("pages", {})
    choices = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        image_url = info.get("thumburl") or info.get("url")
        if image_url and image_url.startswith("https://"):
            choices.append((image_url, page.get("title", ""), info.get("descriptionurl", "")))
    if not choices:
        raise RuntimeError("Tidak ada gambar yang cocok pada Wikimedia Commons.")
    return random.choice(choices)


async def fetch_anime_image(category, session):
    async with session.get(
        f"https://nekos.best/api/v2/{category}",
        headers={"User-Agent": "KatsuUserbot (https://github.com/katsucodeid)"},
    ) as response:
        response.raise_for_status()
        payload = await response.json()
    results = payload.get("results") or []
    if not results or not results[0].get("url"):
        raise RuntimeError("Penyedia anime tidak mengembalikan gambar.")
    item = results[0]
    return item["url"], item.get("artist_name", category), item.get("source_url", "")


@PY.UBOT("cecan")
@PY.TOP_CMD
async def cecan(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.cecan indonesia</code> atau <code>.cecan neko</code>"
        )

    category = message.command[1].lower()
    if category not in COUNTRIES and category not in ANIME_CATEGORIES:
        valid = ", ".join(sorted(list(COUNTRIES) + list(ANIME_CATEGORIES)))
        return await message.reply_text(f"Kategori tidak dikenal. Pilihan: <code>{valid}</code>")

    status = await message.reply_text("🖼️ Sedang mencari gambar...")
    try:
        timeout = aiohttp.ClientTimeout(total=20)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            if category in ANIME_CATEGORIES:
                image_url, credit, source = await fetch_anime_image(category, session)
            else:
                image_url, credit, source = await fetch_commons_image(COUNTRIES[category], session)

        caption = f"🖼️ <b>{escape(category.title())}</b>\n<i>{escape(str(credit)[:160])}</i>"
        if source and source.startswith(("https://", "http://")):
            caption += f'\n<a href="{escape(source, quote=True)}">Sumber gambar</a>'
        await client.send_photo(
            message.chat.id,
            photo=image_url,
            caption=caption,
            reply_to_message_id=message.id,
        )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            f"❌ Gagal mengambil gambar: <code>{escape(str(error)[:300])}</code>"
        )
