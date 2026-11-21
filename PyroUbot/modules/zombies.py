import asyncio

from pyrogram.enums import ChatType, ChatMemberStatus
from pyrogram.errors import FloodWait, RPCError

from PyroUbot import *

__MODULE__ = "zombies"
__HELP__ = """
<blockquote>Bantuan untuk membersihkan akun terhapus.

Perintah: <code>{0}zombies</code>
Mengeluarkan akun terhapus dari grup atau channel tempat perintah dijalankan.
Bot/userbot harus menjadi admin dan memiliki izin membatasi anggota.
</blockquote>
"""


@PY.UBOT("zombies")
@PY.TOP_CMD
async def zombies_cleanup(client, message):
    chat = message.chat
    allowed_types = (ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL)

    if chat.type not in allowed_types:
        return await message.reply_text(
            "Perintah ini hanya dapat digunakan di grup atau channel."
        )

    status = await message.reply_text(
        "🔎 Memeriksa anggota dan mencari akun terhapus..."
    )

    removed = 0
    failed = 0
    scanned = 0

    try:
        # Telegram hanya mengizinkan penghapusan anggota jika akun memiliki
        # hak admin yang sesuai. Periksa hak tersebut sebelum mulai memindai.
        me = await client.get_chat_member(chat.id, client.me.id)
        if me.status != ChatMemberStatus.OWNER and not getattr(
            me, "privileges", None
        ):
            return await status.edit_text(
                "❌ Userbot harus menjadi admin di chat ini."
            )

        privileges = getattr(me, "privileges", None)
        if me.status != ChatMemberStatus.OWNER and not getattr(
            privileges, "can_restrict_members", False
        ):
            return await status.edit_text(
                "❌ Userbot tidak memiliki izin untuk mengeluarkan anggota."
            )

        async for member in client.get_chat_members(chat.id):
            scanned += 1
            user = getattr(member, "user", None)
            if not user or not getattr(user, "is_deleted", False):
                continue

            # Akun deleted yang berstatus admin/owner tidak diproses.
            if member.status in (
                ChatMemberStatus.OWNER,
                ChatMemberStatus.ADMINISTRATOR,
            ):
                failed += 1
                continue

            try:
                # Ban lalu langsung unban = kick, bukan blokir permanen.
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

        await status.edit_text(
            "✅ Pemeriksaan selesai.\n"
            f"• Anggota diperiksa: <b>{scanned}</b>\n"
            f"• Akun terhapus dikeluarkan: <b>{removed}</b>\n"
            f"• Gagal/dilewati: <b>{failed}</b>"
        )

    except FloodWait as exc:
        await status.edit_text(
            f"⏳ Telegram membatasi permintaan. Coba lagi dalam {exc.value} detik."
        )
    except RPCError as exc:
        await status.edit_text(
            "❌ Tidak dapat memeriksa anggota. Pastikan userbot memiliki "
            "akses admin dan izin yang diperlukan.\n"
            f"<code>{type(exc).__name__}</code>"
        )
