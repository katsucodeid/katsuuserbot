from html import escape
from urllib.parse import urlparse

from PyroUbot import *


__MODULE__ = "ᴄᴀᴘᴄᴜᴛ ᴅʟ"
__HELP__ = """
<blockquote><b>CapCut template helper</b>
Perintah: <code>{0}capdl [link CapCut]</code>

Membagikan tautan resmi CapCut dan petunjuk membuka template.
Pengunduhan otomatis template tidak disediakan karena CapCut tidak menyediakan API publik gratis untuk mengambil video template.
</blockquote>
"""


@PY.UBOT("capdl")
async def capcut_download(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Gunakan format: <code>.capdl https://www.capcut.com/t/...</code>"
        )

    url = message.command[1].strip()
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme not in ("http", "https") or not (
        host == "capcut.com" or host.endswith(".capcut.com")
    ):
        return await message.reply_text("Tautan harus berasal dari situs resmi CapCut.")

    await message.reply_text(
        "🎬 <b>Tautan template CapCut</b>\n\n"
        f'<a href="{escape(url, quote=True)}">Buka template di CapCut</a>\n\n'
        "Untuk menyimpan video template: buka tautan melalui aplikasi CapCut di ponsel, "
        "pilih <b>Gunakan template</b> atau buka pratinjau, lalu gunakan opsi <b>Simpan video</b> jika tersedia.\n\n"
        "<i>Catatan: fitur template komunitas dan pengalihan template terutama didukung di aplikasi seluler. "
        "Ketersediaan dapat berbeda menurut wilayah dan akun.</i>",
        disable_web_page_preview=False,
    )
