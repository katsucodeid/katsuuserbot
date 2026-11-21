import asyncio

from pyrogram import filters
from pyrogram.enums import ChatType, ChatMemberStatus
from pyrogram.errors import FloodWait, RPCError

from PyroUbot import *
from PyroUbot.core.helpers._cmd import if_sudo

__MODULE__ = "zombies"
__HELP__ = """
<blockquote>Bantuan untuk membersihkan akun terhapus.

Perintah: <code>{0}zombies</code>
Mengeluarkan akun terhapus dari grup atau channel tempat perintah dijalankan.
Di channel, postingan perintah akan diubah menjadi status proses dan hasil.
Userbot harus menjadi admin dan memiliki izin membatasi anggota.
</blockquote>
"""


async def _zombies_access(_, client, message):
    # Filter akses umum menolak channel post karena tidak memiliki from_user.
    # Untuk perintah ini saja, izinkan post yang dikirim atas identitas channel.
    if message.chat and message.chat.type == ChatType.CHANNEL:
        sender_chat = getattr(message, "sender_chat", None)
        return bool(sender_chat and sender_chat.id == message.chat.id)

    return await if_sudo(_, client, message)


async def _set_status(client, message, text, current_status=None):
    """Edit postingan command di channel; gunakan balasan status di grup."""
    if message.chat.type == ChatType.CHANNEL:
        target = current_status or message
        try:
            return await target.edit_text(text, disable_web_page_preview=True)
        except RPCError:
            if current_status is not None:
                raise
            # Fallback hanya jika Telegram tidak mengizinkan edit post sumber.
            return await client.send_message(message.chat.id, text)

    if current_status is not None:
        return await current_status.edit_text(text, disable_web_page_preview=True)
    return await message.reply_text(text, disable_web_page_preview=True)


@PY.UBOT("zombies", filter=filters.create(_zombies_access))
@PY.TOP_CMD
async def zombies_cleanup(client, message):
    chat = message.chat
    allowed_types = (ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL)

    if chat.type not in allowed_types:
        return await message.reply_text(
            "Perintah ini hanya dapat digunakan di grup atau channel."
        )

    progress_text = "🔎 Memeriksa anggota dan mencari akun terhapus..."
    status = await _set_status(client, message, progress_text)

    removed = 0
    failed = 0
    scanned = 0

    try:
        me = await client.get_chat_member(chat.id, client.me.id)
        if me.status != ChatMemberStatus.OWNER and not getattr(
            me, "privileges", None
        ):
            return await _set_status(
                client, message, "❌ Userbot harus menjadi admin di chat ini.", status
            )

        privileges = getattr(me, "privileges", None)
        if me.status != ChatMemberStatus.OWNER and not getattr(
            privileges, "can_restrict_members", False
        ):
            return await _set_status(
                client,
                message,
                "❌ Userbot tidak memiliki izin untuk mengeluarkan anggota.",
                status,
            )

        async for member in client.get_chat_members(chat.id):
            scanned += 1
            user = getattr(member, "user", None)
            if not user or not getattr(user, "is_deleted", False):
                continue

            if member.status in (
                ChatMemberStatus.OWNER,
                ChatMemberStatus.ADMINISTRATOR,
            ):
                failed += 1
                continue

            try:
                await client.ban_chat_member(chat.id, user.id)
                await client.unban_chat_member(chat.id, user.id)
                removed += 1
            except FloodWait as exc:
                await asyncio.sleep(exc.value)
                try:
                    await client.ban_chat_member(chat.id, user.id)
                    await client.unban_chat_member(chat.id, user.id)
                    removed += 1
                except RPCError:
                    failed += 1
            except RPCError:
                failed += 1

        result = (
            "✅ <b>Pemeriksaan selesai.</b>\n"
            f"• Anggota diperiksa: <b>{scanned}</b>\n"
            f"• Akun terhapus dikeluarkan: <b>{removed}</b>\n"
            f"• Gagal/dilewati: <b>{failed}</b>"
        )
        await _set_status(client, message, result, status)

    except FloodWait as exc:
        await _set_status(
            client,
            message,
            f"⏳ Telegram membatasi permintaan. Coba lagi dalam {exc.value} detik.",
            status,
        )
    except RPCError as exc:
        await _set_status(
            client,
            message,
            "❌ Tidak dapat memeriksa anggota. Pastikan userbot memiliki "
            "akses admin dan izin yang diperlukan.\n"
            f"<code>{type(exc).__name__}</code>",
            status,
        )
