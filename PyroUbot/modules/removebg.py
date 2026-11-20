import asyncio
import os
import tempfile
from io import BytesIO

from rembg import new_session, remove

from PyroUbot import *


__MODULE__ = "ʀᴇᴍᴏᴠᴇʙɢ"
__HELP__ = """
<blockquote><b>Remove Background Lokal</b>
Perintah: <code>{0}rmbg</code> dengan membalas foto.

Menghapus latar belakang secara lokal memakai rembg/u2netp. Tidak memerlukan API key.
Model diunduh sekali saat pertama digunakan dan dipakai ulang dari cache.
</blockquote>
"""

_SESSION = None


def _remove_background(image_bytes):
    global _SESSION
    if _SESSION is None:
        _SESSION = new_session("u2netp")
    return remove(image_bytes, session=_SESSION, alpha_matting=False)


@PY.UBOT("rmbg")
@PY.TOP_CMD
async def rbg_cmd(client, message):
    reply = message.reply_to_message
    if not reply or not (reply.photo or (reply.document and (reply.document.mime_type or "").startswith("image/"))):
        return await message.reply_text("Balas foto atau dokumen gambar dengan perintah <code>.rmbg</code>.")

    status = await message.reply_text("✂️ Menghapus latar belakang secara lokal...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_rmbg_") as folder:
            source = await client.download_media(reply, file_name=os.path.join(folder, "input"))
            if not source:
                raise RuntimeError("Gambar tidak dapat diunduh dari Telegram.")
            with open(source, "rb") as file:
                image_bytes = file.read()
            result = await asyncio.to_thread(_remove_background, image_bytes)
            output = BytesIO(result)
            output.name = "katsu_no_background.png"
            output.seek(0)
            await client.send_document(
                message.chat.id,
                output,
                file_name=output.name,
                force_document=True,
                caption="✅ <b>Latar belakang berhasil dihapus secara lokal.</b>",
                reply_to_message_id=message.id,
            )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Penghapusan latar belakang gagal. Pastikan model rembg berhasil diunduh saat pemakaian pertama. "
            f"Detail: <code>{str(error)[:300]}</code>"
        )
