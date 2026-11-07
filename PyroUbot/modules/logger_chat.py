from datetime import datetime

from pyrogram import filters

from PyroUbot import *

__MODULE__ = "logger_chat"
__HELP__ = """
<blockquote><b>Bantuan Untuk Logger Chat

Perintah : <code>{0}logger on</code>
Membuat grup logger "KatsuCode Logger Chat" (jika belum ada) dan mengaktifkan logger.

Perintah : <code>{0}logger off</code>
Menonaktifkan logger chat (grup tetap ada, tapi tidak menerima log).

Perintah : <code>{0}logger status</code>
Melihat status logger chat saat ini.</b></blockquote>
"""

LOGGER_CHAT_ID_KEY = "LOGGER_CHAT_ID"
LOGGER_CHAT_ENABLED_KEY = "LOGGER_CHAT_ENABLED"
LOGGER_CHAT_TITLE = "KatsuCode Logger Chat"


def _sender_name(message):
    if message.from_user:
        full_name = f"{message.from_user.first_name} {message.from_user.last_name or ''}".strip()
        return full_name, message.from_user.id
    if message.sender_chat:
        return message.sender_chat.title, message.sender_chat.id
    return "Unknown", 0


async def get_or_create_logger_group(client):
    logger_chat_id = await get_vars(client.me.id, LOGGER_CHAT_ID_KEY)
    if logger_chat_id:
        return int(logger_chat_id)

    created = await client.create_supergroup(
        LOGGER_CHAT_TITLE,
        "Grup otomatis untuk Logger Chat KatsuCode.",
    )
    await set_vars(client.me.id, LOGGER_CHAT_ID_KEY, str(created.id))
    return int(created.id)


async def build_log_header(message):
    sender_name, sender_id = _sender_name(message)
    chat_title = getattr(message.chat, "title", None) or "Private Chat"
    chat_id = message.chat.id
    msg_id = message.id
    timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    return (
        "<b>📥 LOGGER CHAT</b>\n"
        f"<b>Waktu:</b> <code>{timestamp}</code>\n"
        f"<b>Pengirim:</b> {sender_name} (<code>{sender_id}</code>)\n"
        f"<b>Chat:</b> {chat_title} (<code>{chat_id}</code>)\n"
        f"<b>Message ID:</b> <code>{msg_id}</code>"
    )


async def reupload_with_colong_logic(client, logger_chat_id, message):
    header = await build_log_header(message)
    caption_tail = message.caption or ""
    full_caption = f"{header}\n\n{caption_tail}".strip()
    media_path = None

    try:
        if message.text:
            return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n{message.text}")

        if message.photo:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh photo untuk logger.</b>")
            return await safe_send(client.send_photo, logger_chat_id, media_path, caption=full_caption)

        if message.video:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh video untuk logger.</b>")
            return await safe_send(client.send_video, logger_chat_id, media_path, caption=full_caption)

        if message.audio:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh audio untuk logger.</b>")
            return await safe_send(client.send_audio, logger_chat_id, media_path, caption=full_caption)

        if message.voice:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh voice untuk logger.</b>")
            return await safe_send(client.send_voice, logger_chat_id, media_path, caption=full_caption)

        if message.document:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh document untuk logger.</b>")
            return await safe_send(client.send_document, logger_chat_id, media_path, caption=full_caption)

        if message.animation:
            media_path = await safe_download_media(client, message)
            if not media_path:
                return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Gagal mengunduh animation untuk logger.</b>")
            return await safe_send(client.send_animation, logger_chat_id, media_path, caption=full_caption)

        if message.sticker:
            media_path = await safe_download_media(client, message)
            await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Sticker diterima</b>")
            if not media_path:
                return None
            return await safe_send(client.send_sticker, logger_chat_id, media_path)

        if message.video_note:
            media_path = await safe_download_media(client, message)
            await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Video note diterima</b>")
            if not media_path:
                return None
            return await safe_send(client.send_video_note, logger_chat_id, media_path)

        if message.contact:
            return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Contact diterima</b>")

        if message.location or message.venue:
            return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Location/Venue diterima</b>")

        return await safe_send(client.send_message, logger_chat_id, f"{header}\n\n<b>Tipe pesan belum didukung logger.</b>")

    finally:
        safe_remove(media_path)


@PY.UBOT("logger")
@PY.TOP_CMD
async def logger_command(client, message):
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)

    action = message.command[1].lower() if len(message.command) > 1 else "status"

    if action in {"on", "start", "aktif"}:
        logger_chat_id = await get_or_create_logger_group(client)
        await set_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY, True)

        try:
            logger_chat = await client.get_chat(logger_chat_id)
            invite_link = logger_chat.invite_link or "(invite link tidak tersedia)"
        except Exception:
            invite_link = "(invite link tidak tersedia)"

        return await message.reply(
            f"{brhsl}<b>Logger chat aktif.</b>\n"
            f"<b>Grup:</b> {LOGGER_CHAT_TITLE}\n"
            f"<b>ID:</b> <code>{logger_chat_id}</code>\n"
            f"<b>Link:</b> {invite_link}"
        )

    if action in {"off", "stop", "mati"}:
        await set_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY, False)
        return await message.reply(f"{brhsl}<b>Logger chat dinonaktifkan.</b>")

    if action == "status":
        enabled_value = await get_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY)
        enabled = enabled_value is True or str(enabled_value).lower() == "true"
        logger_chat_id = await get_vars(client.me.id, LOGGER_CHAT_ID_KEY)
        return await message.reply(
            f"<b>Status Logger:</b> {'AKTIF' if enabled else 'NONAKTIF'}\n"
            f"<b>Logger Chat ID:</b> <code>{logger_chat_id or '-'}</code>"
        )

    return await message.reply(f"{ggl}<b>Gunakan: logger [on/off/status]</b>")


async def process_logger_message(client, message):
    try:
        enabled_value = await get_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY)
        enabled = enabled_value is True or str(enabled_value).lower() == "true"
        if not enabled:
            return

        logger_chat_id = await get_vars(client.me.id, LOGGER_CHAT_ID_KEY)
        if not logger_chat_id:
            return

        logger_chat_id = int(logger_chat_id)

        if message.chat.id == logger_chat_id:
            return

        if message.from_user and message.from_user.is_self:
            return

        await reupload_with_colong_logic(client, logger_chat_id, message)

    except Exception:
        pass


@PY.NO_CMD_UBOT("LOGS_PRIVATE", ubot)
async def logger_private_listener(client, message):
    await process_logger_message(client, message)


@PY.NO_CMD_UBOT("LOGS_GROUP", ubot)
async def logger_group_listener(client, message):
    await process_logger_message(client, message)
