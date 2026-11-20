import asyncio

from PyroUbot import *
from PyroUbot.modules.ephoto import render_poster


__MODULE__ = "sᴛᴀʙɪʟɪᴛʏ sᴛʏʟᴇ"
__HELP__ = """
<blockquote><b>Stability-style poster lokal</b>
Perintah: <code>{0}stabilityai [teks]</code>

Membuat poster tipografi lokal. Ini bukan model generatif Stability AI dan tidak memerlukan API key.
</blockquote>
"""


@PY.UBOT("stabilityai")
async def stability_local(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Contoh: <code>.stabilityai KatsuCode</code>")
    text = " ".join(message.command[1:])
    status = await message.reply_text("🎨 Membuat poster...")
    try:
        image = await asyncio.to_thread(render_poster, text, "stabilityai")
        await client.send_photo(message.chat.id, image, caption="Poster tipografi lokal — bukan gambar AI.")
        await status.delete()
    except Exception as error:
        await status.edit_text(f"❌ Gagal: <code>{str(error)[:250]}</code>")
