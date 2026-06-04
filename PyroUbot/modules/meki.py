from urllib.parse import parse_qs, urlparse

import os

from pyrogram.errors import RPCError

from PyroUbot import *

__MODULE__ = "meki"
__HELP__ = """
<blockquote><b>Bantuan Untuk Meki

Perintah : <code>{0}meki</code> [link_private]
Contoh : <code>{0}meki tg://openmessage?user_id=123456789&message_id=178898</code>

Fungsi:
- Menyalin pesan private dari link.
- Support teks, foto/video/file, dengan atau tanpa caption.</b></blockquote>
"""


def parse_private_link(link: str):
    if link.startswith("tg://openmessage?"):
        query = parse_qs(urlparse(link).query)
        user_id = query.get("user_id", [None])[0]
        message_id = query.get("message_id", [None])[0]
        if not user_id or not message_id:
            raise ValueError("Link private tidak valid.")
        return int(user_id), int(message_id)

    if "t.me/c/" in link:
        parts = link.rstrip("/").split("/")
        return int(f"-100{parts[-2]}"), int(parts[-1])

    if "t.me/" in link:
        parts = link.rstrip("/").split("/")
        return parts[-2], int(parts[-1])

    raise ValueError("Format link tidak didukung.")


async def reupload_message(client, target_chat_id: int, source_message):
    caption = source_message.caption or None
    media_path = None

    try:
        if source_message.text:
            return await client.send_message(target_chat_id, source_message.text)

        if source_message.photo:
            media_path = await client.download_media(source_message)
            return await client.send_photo(target_chat_id, media_path, caption=caption)

        if source_message.video:
            media_path = await client.download_media(source_message)
            return await client.send_video(target_chat_id, media_path, caption=caption)

        if source_message.audio:
            media_path = await client.download_media(source_message)
            return await client.send_audio(target_chat_id, media_path, caption=caption)

        if source_message.voice:
            media_path = await client.download_media(source_message)
            return await client.send_voice(target_chat_id, media_path, caption=caption)

        if source_message.document:
            media_path = await client.download_media(source_message)
            return await client.send_document(target_chat_id, media_path, caption=caption)

        if source_message.animation:
            media_path = await client.download_media(source_message)
            return await client.send_animation(target_chat_id, media_path, caption=caption)

        if source_message.sticker:
            media_path = await client.download_media(source_message)
            return await client.send_sticker(target_chat_id, media_path)

        if source_message.video_note:
            media_path = await client.download_media(source_message)
            return await client.send_video_note(target_chat_id, media_path)

        raise ValueError("Jenis pesan ini belum didukung.")
    finally:
        if media_path and os.path.exists(media_path):
            os.remove(media_path)


async def safe_delete_message(msg):
    if not msg:
        return
    try:
        await msg.delete()
    except Exception:
        pass


@PY.UBOT("meki")
@PY.TOP_CMD
async def meki_copy(client, message):
    link = get_arg(message)
    if not link:
        return await message.reply_text(
            f"Gunakan format:\n<code>{(await client.get_prefix(client.me.id))[0]}meki tg://openmessage?user_id=123456789&message_id=1</code>"
        )

    process_msg = await message.reply_text("⏳ Sedang memproses pesan, mohon tunggu...")

    try:
        chat_id, message_id = parse_private_link(link.strip())
        source_message = await client.get_messages(chat_id, message_id)

        if not source_message:
            return await message.reply_text("❌ Pesan tidak ditemukan.")

        await reupload_message(client, message.chat.id, source_message)
        await message.delete()

    except ValueError as error:
        await message.reply_text(f"❌ {error}")
    except RPCError as error:
        await message.reply_text(f"❌ Gagal menyalin pesan: {error}")
    except Exception as error:
        await message.reply_text(f"❌ Terjadi error: {error}")
    finally:
        await safe_delete_message(process_msg)
