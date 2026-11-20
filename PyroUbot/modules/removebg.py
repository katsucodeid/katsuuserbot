import asyncio
import os
import tempfile
from io import BytesIO

import requests

from PyroUbot import *


__MODULE__ = "ʀᴇᴍᴏᴠᴇʙɢ"
__HELP__ = """
<blockquote><b>Remove Background — remove.bg API</b>
Perintah: <code>{0}rmbg</code> dengan membalas foto atau dokumen gambar.

Memakai API resmi remove.bg. Isi <code>RMBG_API</code> pada file <code>.env</code>.
API key tidak ditulis langsung di source code.
</blockquote>
"""


def _remove_background_api(image_path, api_key):
    with open(image_path, "rb") as image_file:
        response = requests.post(
            "https://api.remove.bg/v1.0/removebg",
            headers={"X-Api-Key": api_key},
            files={"image_file": image_file},
            data={"size": "auto", "format": "png"},
            timeout=(20, 120),
        )

    content_type = response.headers.get("Content-Type", "").lower()
    if response.status_code != 200:
        try:
            detail = response.json().get("errors", [{}])[0].get("title")
        except Exception:
            detail = response.text[:300]
        raise RuntimeError(
            f"remove.bg API ({response.status_code}): {detail or 'Permintaan ditolak'}"
        )
    if not content_type.startswith("image/"):
        raise RuntimeError("API tidak mengembalikan file gambar.")
    return response.content


@PY.UBOT("rmbg")
@PY.TOP_CMD
async def rbg_cmd(client, message):
    if not RMBG_API:
        return await message.reply_text(
            "❌ API key belum diatur. Tambahkan <code>RMBG_API=API_KEY_KAMU</code> ke file <code>.env</code>, lalu restart bot."
        )

    reply = message.reply_to_message
    if not reply or not (
        reply.photo
        or (reply.document and (reply.document.mime_type or "").startswith("image/"))
    ):
        return await message.reply_text(
            "Balas foto atau dokumen gambar dengan perintah <code>.rmbg</code>."
        )

    status = await message.reply_text("✂️ Mengirim gambar ke remove.bg API...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_rmbg_") as folder:
            source = await client.download_media(
                reply, file_name=os.path.join(folder, "input")
            )
            if not source:
                raise RuntimeError("Gambar tidak dapat diunduh dari Telegram.")

            result = await asyncio.to_thread(
                _remove_background_api, source, RMBG_API
            )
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
            "❌ Penghapusan latar belakang gagal. Periksa API key, kuota remove.bg, "
            "dan koneksi server.\\n"
            f"Detail: <code>{str(error)[:350]}</code>"
        )
