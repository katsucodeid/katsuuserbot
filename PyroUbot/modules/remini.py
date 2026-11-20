import asyncio
import os
import tempfile
from io import BytesIO

import cv2
import numpy as np

from PyroUbot import *


__MODULE__ = "remini"
__HELP__ = """
<blockquote><b>Enhance Foto Lokal</b>
Perintah: <code>{0}remini</code> atau <code>{0}hd</code> dengan membalas foto.

Memperbesar 2x, mengurangi noise, dan mempertajam foto menggunakan OpenCV.
Ini peningkatan gambar klasik, bukan model AI super-resolution.
</blockquote>
"""


def enhance_image(image_bytes):
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("File bukan gambar yang dapat dibaca.")

    height, width = image.shape[:2]
    if max(height, width) > 2500:
        scale = 1.0
    else:
        scale = 2.0

    enlarged = cv2.resize(
        image,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_LANCZOS4,
    )
    denoised = cv2.fastNlMeansDenoisingColored(enlarged, None, 3, 3, 7, 21)
    blurred = cv2.GaussianBlur(denoised, (0, 0), 1.1)
    sharpened = cv2.addWeighted(denoised, 1.35, blurred, -0.35, 0)
    success, encoded = cv2.imencode(".jpg", sharpened, [cv2.IMWRITE_JPEG_QUALITY, 94])
    if not success:
        raise RuntimeError("Gambar hasil tidak dapat disimpan.")
    return encoded.tobytes()


@PY.UBOT("remini|hd")
@PY.TOP_CMD
async def process_image(client, message):
    reply = message.reply_to_message
    if not reply or not reply.photo:
        return await message.reply_text("Balas sebuah foto dengan perintah <code>.remini</code>.")

    status = await message.reply_text("✨ Memperbaiki gambar secara lokal...")
    try:
        with tempfile.TemporaryDirectory(prefix="katsu_enhance_") as folder:
            path = await client.download_media(reply, file_name=os.path.join(folder, "input.jpg"))
            with open(path, "rb") as file:
                original = file.read()
            result = await asyncio.to_thread(enhance_image, original)
            output = BytesIO(result)
            output.name = "katsu_enhanced.jpg"
            await client.send_photo(
                message.chat.id,
                output,
                caption="✨ <b>Foto selesai ditingkatkan dengan OpenCV lokal.</b>",
                reply_to_message_id=message.id,
            )
        await status.delete()
    except Exception as error:
        await status.edit_text(f"❌ Gagal meningkatkan foto: <code>{str(error)[:300]}</code>")


@PY.BOT("hd")
@PY.TOP_CMD
async def process_image_bot(client, message):
    await process_image(client, message)
