from datetime import datetime
from html import escape

from pyrogram.enums import ChatType, ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *

__MODULE__ = "logger_chat"
__HELP__ = """
<blockquote><b>Bantuan Untuk Logger Chat

Perintah : <code>{0}logger on</code>
Membuat grup logger "KatsuCode Logger Chat" (jika belum ada) dan mengaktifkan logger.

Perintah : <code>{0}logger off</code>
Menonaktifkan logger chat (grup tetap ada, tapi tidak menerima log).

Perintah : <code>{0}logger status</code>
Melihat status logger chat saat ini.\\n\\nLogger hanya merekam pesan pribadi masuk dan pesan grup yang menyebut/menandai akun userbot.</b></blockquote>
"""

LOGGER_CHAT_ID_KEY = "LOGGER_CHAT_ID"
LOGGER_CHAT_ENABLED_KEY = "LOGGER_CHAT_ENABLED"
LOGGER_CHAT_TITLE = "KatsuCode Logger Chat"


def _normalize_logged_text(value):
    """Convert escaped newline sequences into real line breaks for readable logs."""
    text = str(value or "")
    return (
        text.replace("\\r\\n", "\n")
        .replace("\\n", "\n")
        .replace("\\r", "\n")
    )


def _sender_info(message):
    """Return a display name, a useful Telegram deep link and sender ID."""
    user = getattr(message, "from_user", None)
    if user:
        name = " ".join(
            part for part in (user.first_name, user.last_name or "") if part
        ).strip() or "Pengguna Telegram"

        chat = getattr(message, "chat", None)
        if getattr(chat, "type", None) == ChatType.PRIVATE:
            # Opens this exact incoming private message, not just the user's profile.
            url = f"tg://openmessage?user_id={user.id}&message_id={message.id}"
        else:
            url = f"tg://user?id={user.id}"
        return name, url, user.id

    sender_chat = getattr(message, "sender_chat", None)
    if sender_chat:
        name = sender_chat.title or "Channel/Grup"
        username = getattr(sender_chat, "username", None)
        url = f"https://t.me/{username}" if username else None
        return name, url, sender_chat.id

    return "Pengirim tidak diketahui", None, 0


def _message_link(message):
    """Get a Telegram deep link to the original message when Telegram exposes one."""
    try:
        return message.link
    except (AttributeError, TypeError, ValueError):
        return None


def _navigation_markup(message, sender_url):
    buttons = []
    if sender_url:
        buttons.append(InlineKeyboardButton("👤 Buka pengirim", url=sender_url))

    chat_link = _message_link(message)
    if chat_link:
        buttons.append(InlineKeyboardButton("💬 Buka chat / pesan asal", url=chat_link))
    else:
        chat = getattr(message, "chat", None)
        username = getattr(chat, "username", None)
        if username:
            buttons.append(
                InlineKeyboardButton("💬 Buka grup", url=f"https://t.me/{username}")
            )

    return InlineKeyboardMarkup([buttons]) if buttons else None


async def get_or_create_logger_group(client):
    logger_chat_id = await get_vars(client.me.id, LOGGER_CHAT_ID_KEY)
    if logger_chat_id:
        try:
            chat = await client.get_chat(int(logger_chat_id))
            return int(chat.id)
        except Exception as error:
            # A deleted/inaccessible logger group must not silently disable logging.
            print(f"[LOGGER CHAT] Grup tersimpan tidak dapat diakses: {error}")
            await remove_vars(client.me.id, LOGGER_CHAT_ID_KEY)

    created = await client.create_supergroup(
        LOGGER_CHAT_TITLE,
        "Grup otomatis untuk Logger Chat KatsuCode.",
    )
    await set_vars(client.me.id, LOGGER_CHAT_ID_KEY, str(created.id))
    return int(created.id)


async def build_log_header(message):
    sender_name, sender_url, sender_id = _sender_info(message)
    chat = getattr(message, "chat", None)
    chat_title = getattr(chat, "title", None) or getattr(chat, "first_name", None) or "Private Chat"
    chat_id = getattr(chat, "id", 0)
    msg_id = getattr(message, "id", 0)
    timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    safe_sender = escape(str(sender_name))
    safe_chat = escape(str(chat_title))
    if sender_url:
        sender_html = f'<a href="{escape(sender_url, quote=True)}">{safe_sender}</a>'
    else:
        sender_html = safe_sender

    chat_link = _message_link(message)
    if chat_link:
        chat_html = f'<a href="{escape(chat_link, quote=True)}">{safe_chat}</a>'
    else:
        chat_html = safe_chat

    return (
        "<b>📥 LOGGER CHAT</b>\n"
        f"<b>Waktu:</b> <code>{timestamp}</code>\n"
        f"<b>Pengirim:</b> {sender_html} (<code>{sender_id}</code>)\n"
        f"<b>Chat:</b> {chat_html} (<code>{chat_id}</code>)\n"
        f"<b>Message ID:</b> <code>{msg_id}</code>"
    ), sender_url


async def _send_text(client, logger_chat_id, message, text):
    header, sender_url = await build_log_header(message)
    raw_text = _normalize_logged_text(text)
    markup = _navigation_markup(message, sender_url)

    # Telegram membatasi satu pesan teks. Pecah pesan panjang agar tidak hilang.
    chunks = [raw_text[index:index + 3000] for index in range(0, len(raw_text), 3000)] or [""]
    sent = None
    for index, chunk in enumerate(chunks):
        part_header = header if index == 0 else "<b>📥 LOGGER CHAT — LANJUTAN</b>"
        sent = await safe_send(
            client.send_message,
            logger_chat_id,
            f"{part_header}\n\n{escape(chunk)}",
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
            reply_markup=markup if index == 0 else None,
        )
    return sent


async def reupload_with_colong_logic(client, logger_chat_id, message):
    header, sender_url = await build_log_header(message)
    markup = _navigation_markup(message, sender_url)
    caption = escape(_normalize_logged_text(message.caption or "")[:350])
    full_caption = f"{header}\n\n{caption}".strip()[:1024]

    media_path = None
    try:
        if message.text:
            return await _send_text(client, logger_chat_id, message, message.text)

        media_methods = (
            ("photo", "send_photo"),
            ("video", "send_video"),
            ("audio", "send_audio"),
            ("voice", "send_voice"),
            ("document", "send_document"),
            ("animation", "send_animation"),
        )
        for attribute, method_name in media_methods:
            if getattr(message, attribute, None):
                media_path = await safe_download_media(client, message)
                if not media_path:
                    return await _send_text(
                        client, logger_chat_id, message,
                        f"Gagal mengunduh {attribute} untuk logger. Lihat log server untuk detail.",
                    )
                return await safe_send(
                    getattr(client, method_name),
                    logger_chat_id,
                    media_path,
                    caption=full_caption,
                    parse_mode=ParseMode.HTML,
                    reply_markup=markup,
                )

        if message.sticker:
            await _send_text(client, logger_chat_id, message, "Sticker diterima.")
            media_path = await safe_download_media(client, message)
            if media_path:
                return await safe_send(
                    client.send_sticker, logger_chat_id, media_path, reply_markup=markup
                )
            return None

        if message.video_note:
            await _send_text(client, logger_chat_id, message, "Video note diterima.")
            media_path = await safe_download_media(client, message)
            if media_path:
                return await safe_send(
                    client.send_video_note, logger_chat_id, media_path
                )
            return None

        if message.contact:
            return await _send_text(client, logger_chat_id, message, "Contact diterima.")

        if message.location or message.venue:
            return await _send_text(client, logger_chat_id, message, "Location/Venue diterima.")

        return await _send_text(
            client, logger_chat_id, message, "Tipe pesan belum didukung logger."
        )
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
            f"<b>Grup:</b> {escape(LOGGER_CHAT_TITLE)}\n"
            f"<b>ID:</b> <code>{logger_chat_id}</code>\n"
            f"<b>Link:</b> {escape(invite_link)}",
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )

    if action in {"off", "stop", "mati"}:
        await set_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY, False)
        return await message.reply(f"{brhsl}<b>Logger chat dinonaktifkan.</b>", parse_mode=ParseMode.HTML)

    if action == "status":
        enabled_value = await get_vars(client.me.id, LOGGER_CHAT_ENABLED_KEY)
        enabled = enabled_value is True or str(enabled_value).lower() == "true"
        logger_chat_id = await get_vars(client.me.id, LOGGER_CHAT_ID_KEY)
        return await message.reply(
            f"<b>Status Logger:</b> {'AKTIF' if enabled else 'NONAKTIF'}\n"
            f"<b>Logger Chat ID:</b> <code>{escape(str(logger_chat_id or '-'))}</code>",
            parse_mode=ParseMode.HTML,
        )

    return await message.reply(f"{ggl}<b>Gunakan: logger [on/off/status]</b>", parse_mode=ParseMode.HTML)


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
    except Exception as error:
        # Keep one malformed message from breaking future updates, but retain diagnostics.
        print(f"[LOGGER CHAT] Gagal memproses pesan: {type(error).__name__}: {error}")


@PY.NO_CMD_UBOT("LOGS_PRIVATE", ubot)
async def logger_private_listener(client, message):
    await process_logger_message(client, message)


@PY.NO_CMD_UBOT("LOGS_GROUP", ubot)
async def logger_group_listener(client, message):
    await process_logger_message(client, message)
