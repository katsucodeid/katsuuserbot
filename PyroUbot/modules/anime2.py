from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴀɴɪᴍᴇ 2"
__HELP__ = """
<blockquote><b>Anime character search</b>
Perintah: <code>{0}anime [nama karakter]</code>

Contoh: <code>{0}anime megumin</code>, <code>{0}anime itachi</code>, <code>{0}anime yotsuba</code>.
Mencari profil dan gambar karakter dari Tenrai API (gratis, tanpa API key).
</blockquote>
"""


@PY.UBOT("anime")
@PY.TOP_CMD
async def anime_character(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Masukkan nama karakter. Contoh: <code>.anime Megumin</code>"
        )

    query = " ".join(message.command[1:]).strip()
    status = await message.reply_text("🔎 Mencari karakter anime...")
    timeout = aiohttp.ClientTimeout(total=18)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                "https://api.tenrai.org/v1/characters",
                params={"q": query[:100], "limit": 1, "sfw-strict": "true"},
                headers={"User-Agent": "KatsuUserbot/1.0"},
            ) as response:
                if response.status == 429:
                    raise RuntimeError("Batas permintaan tercapai. Tunggu sebentar lalu coba lagi.")
                response.raise_for_status()
                payload = await response.json()

        results = payload.get("data") or []
        if not results:
            return await status.edit_text(
                f"Karakter <b>{escape(query)}</b> tidak ditemukan. Coba ejaan atau nama alternatif."
            )

        character = results[0]
        images = character.get("images") or {}
        image_url = (
            images.get("webp", {}).get("image_url")
            or images.get("jpg", {}).get("image_url")
        )
        if not image_url:
            raise RuntimeError("Profil ditemukan, tetapi gambar karakter tidak tersedia.")

        name = escape(character.get("name") or query)
        mal_url = character.get("url")
        caption = f"🎴 <b>{name}</b>"
        if character.get("name_kanji"):
            caption += f"\nNama Jepang: {escape(character['name_kanji'])}"
        if mal_url and mal_url.startswith(("https://", "http://")):
            caption += f'\n<a href="{escape(mal_url, quote=True)}">Lihat profil karakter</a>'
        caption += "\n<i>Data: Tenrai API · hasil pencarian SFW</i>"

        await client.send_photo(
            message.chat.id,
            photo=image_url,
            caption=caption,
            reply_to_message_id=message.id,
        )
        await status.delete()

    except Exception as error:
        await status.edit_text(
            f"❌ Pencarian karakter gagal: <code>{escape(str(error)[:300])}</code>"
        )
