from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴋᴏᴅᴇ ᴘᴏs"
__HELP__ = """
<blockquote><b>Pencarian Kode Pos Indonesia</b>
Perintah: <code>{0}kdps [nama desa/kecamatan/kota]</code>
Contoh: <code>{0}kdps Danasari</code>

Sumber data: API kodepos open-source, tanpa API key.
</blockquote>
"""


@PY.UBOT("kdps")
@PY.TOP_CMD
async def search_postal_code(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.kdps Sukarasa Bandung</code>"
        )

    query = " ".join(message.command[1:]).strip()
    status = await message.reply_text("📮 Sedang mencari kode pos...")
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                "https://kodepos.vercel.app/search/",
                params={"q": query[:120]},
            ) as response:
                response.raise_for_status()
                payload = await response.json()

        results = payload.get("data") or []
        if not results:
            return await status.edit_text(
                f"Kode pos untuk <b>{escape(query)}</b> tidak ditemukan."
            )

        lines = [f"📮 <b>HASIL KODE POS: {escape(query)}</b>"]
        for item in results[:8]:
            lines.append(
                f"\n<b>{escape(str(item.get('village', '')))}</b> — <code>{escape(str(item.get('code', '')))}</code>\n"
                f"{escape(str(item.get('district', '')))}, "
                f"{escape(str(item.get('regency', '')))}, "
                f"{escape(str(item.get('province', '')))}"
            )
        lines.append("\n<i>Sumber: Kode Pos Open API · data dapat memiliki beberapa desa bernama sama.</i>")
        await status.edit_text("\n".join(lines), disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            f"❌ Pencarian kode pos gagal: <code>{escape(str(error)[:300])}</code>"
        )
