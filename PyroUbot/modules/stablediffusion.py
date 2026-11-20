import asyncio

from PyroUbot import *
from PyroUbot.modules.ephoto import render_poster


__MODULE__ = "sᴛᴀʙʟᴇ ᴅɪғғᴜsɪᴏɴ sᴛʏʟᴇ"
__HELP__ = """
<blockquote><b>Creative poster lokal</b>
Perintah: <code>{0}sd [teks]</code>

Menghasilkan poster tipografi dari teks secara lokal. Bukan hasil model Stable Diffusion dan tidak memakai API berbayar.
</blockquote>
"""


@PY.UBOT("sd")
async def stable_diffusion_local(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Contoh: <code>.sd dunia cyberpunk KatsuCode</code>")
    text = " ".join(message.command[1:])
    status = await message.reply_text("🎨 Membuat poster kreatif...")
    try:
        image = await asyncio.to_thread(render_poster, text, "sd")
        await client.send_photo(message.chat.id, image, caption="Poster tipografi lokal — bukan gambar AI.")
        await status.delete()
    except Exception as error:
        await status.edit_text(f"❌ Gagal: <code>{str(error)[:250]}</code>")
