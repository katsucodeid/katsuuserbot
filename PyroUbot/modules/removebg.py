import asyncio
import os
import tempfile
from io import BytesIO
from html import escape

import requests

from PyroUbot import *
from PyroUbot.config import RMBG_API


__MODULE__ = "ʀᴇᴍᴏᴠᴇʙɢ"
__HELP__ = """
<blockquote><b>Remove Background API</b>
Perintah: <code>{0}rmbg</code> dengan membalas foto.

Menghapus latar belakang menggunakan API resmi remove.bg.
Isi variabel lingkungan <code>RMBG_API</code> dengan API key remove.bg.
API memiliki kuota gratis terbatas sesuai akun remove.bg.
</blockquote>
"""


def _remove_background_api(image_path):
    api_key = (RMBG_API or "").strip()
    if not api_key:
        raise RuntimeError("API key belum diatur. Isi RMBG_API pada PyroUbot/config.py atau file .env lalu restart bot.")

    with open(image_path, "rb") as image_file:
        response = requests.post(
            "https://api.remove.bg/v1.0/removebg",
            headers={"X-Api-Key": api_key},
            files={"image_file": image_file},
            data={"size": "auto"},
            timeout=(20, 180),
        )

    if response.status_code != 200:
        try:
            detail = response.json().get("errors", [{}])[0].get("title", response.text)
        except (ValueError, AttributeError, IndexError):
            detail = response.text
        raise RuntimeError(f"remove.bg API ({response.status_code}): {str(detail)[:220]}")

    if not response.content or not response.headers.get("Content-Type", "").lower().startswith("image/"):
        raise RuntimeError("API tidak mengembalikan file gambar yang valid.")

    return response.content


@PY.UBOT("rmbg")
@PY.TOP_CMD
async def rbg_cmd(client, message):
    reply = message.reply_to_message
    if not reply or not (
        reply.photo
        or (reply.document and (reply.document.mime_type or "").startswith("image/"))
    ):
        return await message.reply_text(
            "Balas foto atau dokumen gambar dengan perintah <code>.rmbg</code>."
        )

    status = await message.reply_text("✂️ Mengirim gambar ke remove.bg...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_rmbg_") as folder:
            source = await client.download_media(
                reply, file_name=os.path.join(folder, "input")
            )
            if not source:
                raise RuntimeError("Gambar tidak dapat diunduh dari Telegram.")

            result = await asyncio.to_thread(_remove_background_api, source)
            output = BytesIO(result)
            output.name = "katsu_no_background.png"
            output.seek(0)

            await client.send_document(
                message.chat.id,
                output,
                file_name=output.name,
                force_document=True,
                caption="✅ <b>Latar belakang berhasil dihapus oleh remove.bg.</b>",
                reply_to_message_id=message.id,
            )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            "❌ Penghapusan latar belakang gagal. "
            f"Detail: <code>{escape(str(error)[:350])}</code>"
        )
