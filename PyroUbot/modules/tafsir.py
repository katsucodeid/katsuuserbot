from html import escape
from urllib.parse import quote

import aiohttp

from PyroUbot import *


__MODULE__ = "tafsir"
__HELP__ = """
<blockquote><b>『 PENCARIAN TAFSIR 』</b>
• <code>{0}tafsir [kata kunci]</code>
Mencari kecocokan kata pada edisi tafsir bahasa Indonesia di AlQuran Cloud.
Tidak memakai API key.
</blockquote>
"""


async def search_tafsir(query):
    timeout = aiohttp.ClientTimeout(total=20)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(
            "https://api.alquran.cloud/v1/edition",
            params={"language": "id", "type": "tafsir"},
        ) as response:
            response.raise_for_status()
            editions_payload = await response.json()

        editions = editions_payload.get("data") or []
        edition = next(
            (item.get("identifier") for item in editions if item.get("identifier")),
            None,
        )
        if not edition:
            edition = "id.indonesian"
            edition_label = "Terjemahan Indonesia (fallback)"
        else:
            edition_label = next(
                (item.get("englishName") or item.get("name") for item in editions
                 if item.get("identifier") == edition),
                "Tafsir Indonesia",
            )

        url = (
            "https://api.alquran.cloud/v1/search/"
            + quote(query[:80], safe="")
            + "/all/"
            + quote(edition, safe=".")
        )
        async with session.get(url) as response:
            response.raise_for_status()
            payload = await response.json()

    if payload.get("code") != 200:
        raise RuntimeError(payload.get("status") or "Pencarian tafsir tidak tersedia.")
    data = payload.get("data") or {}
    return edition_label, data.get("matches") or []


@PY.UBOT("tafsir")
@PY.TOP_CMD
async def tafsir_handler(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Gunakan <code>.tafsir kata kunci</code>. Contoh: <code>.tafsir sabar</code>"
        )

    query = " ".join(message.command[1:]).strip()
    status = await message.reply_text("📖 Sedang mencari tafsir...")
    try:
        edition, matches = await search_tafsir(query)
        if not matches:
            return await status.edit_text(
                f"Tidak ditemukan kecocokan untuk <b>{escape(query)}</b>."
            )

        lines = [
            f"📖 <b>HASIL PENCARIAN: {escape(query)}</b>",
            f"<i>Edisi: {escape(edition)}</i>",
        ]
        for item in matches[:5]:
            surah = item.get("surah") or {}
            surah_number = surah.get("number", "")
            ayah_number = item.get("numberInSurah", "")
            surah_name = surah.get("englishName") or surah.get("name") or "Surah"
            text = item.get("text") or ""
            link = f"https://quran.com/{surah_number}/{ayah_number}"
            lines.append(
                f"\n<b>{escape(str(surah_name))} {surah_number}:{ayah_number}</b>\n"
                f"{escape(str(text)[:700])}\n"
                f'<a href="{escape(link, quote=True)}">Buka ayat</a>'
            )
        lines.append("\n<i>Sumber: AlQuran Cloud. Hasil pencarian bukan pengganti penjelasan ulama.</i>")
        await status.edit_text("\n".join(lines)[:3900], disable_web_page_preview=True)
    except Exception as error:
        await status.edit_text(
            f"❌ Pencarian tafsir gagal: <code>{escape(str(error)[:300])}</code>"
        )
