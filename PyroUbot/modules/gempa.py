from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ɢᴇᴍᴘᴀ"
__HELP__ = """
<blockquote><b>Info Gempa BMKG</b>
Perintah: <code>{0}gempa</code>
Menampilkan informasi gempa bumi terkini dari sumber resmi BMKG.
</blockquote>
"""


@PY.UBOT("gempa")
async def gempa_handler(client, message):
    status = await message.reply_text("🌏 Mengambil informasi gempa terbaru dari BMKG...")
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
            ) as response:
                response.raise_for_status()
                payload = await response.json()

        quake = payload.get("Infogempa", {}).get("gempa")
        if not quake:
            raise RuntimeError("BMKG tidak mengirim data gempa terbaru.")

        fields = (
            ("Tanggal", "Tanggal"),
            ("Waktu", "Jam"),
            ("Magnitudo", "Magnitude"),
            ("Kedalaman", "Kedalaman"),
            ("Lintang", "Lintang"),
            ("Bujur", "Bujur"),
            ("Wilayah", "Wilayah"),
            ("Potensi", "Potensi"),
            ("Dirasakan", "Dirasakan"),
        )
        lines = ["🌏 <b>INFORMASI GEMPA TERKINI — BMKG</b>"]
        for label, key in fields:
            value = quake.get(key)
            if value:
                lines.append(f"• {label}: <b>{escape(str(value))}</b>")

        shakemap = quake.get("Shakemap")
        if shakemap:
            map_url = "https://data.bmkg.go.id/DataMKG/TEWS/" + str(shakemap).lstrip("/")
            lines.append(f'\n<a href="{escape(map_url, quote=True)}">Lihat peta guncangan BMKG</a>')
        lines.append("\n<i>Sumber resmi: BMKG</i>")
        await status.edit_text("\n".join(lines), disable_web_page_preview=False)

    except Exception as error:
        await status.edit_text(
            f"❌ Tidak dapat mengambil data BMKG: <code>{escape(str(error)[:300])}</code>"
        )
