import os
from urllib.parse import parse_qs, urlparse

from pyrogram.errors import RPCError

from PyroUbot import *

__MODULE__ = "ᴄᴏᴘʏ"
__HELP__ = """
<blockquote>Bantuan Untuk Copy

Perintah: <code>{0}copy</code> [tautan_pesan_telegram]
Menyalin pesan Telegram dari tautan publik, grup/channel privat, atau tautan pesan pribadi seperti:
<code>tg://openmessage?user_id=8309861951&message_id=43184</code>

Teks, foto, video, audio, voice, dokumen, animasi, stiker, dan jenis pesan lain disalin mengikuti dukungan Telegram.</blockquote>
"""


def _parse_message_link(link):
    """Return (peer, message_id) for t.me and Telegram openmessage links."""
    parsed = urlparse(link.strip())

    if parsed.scheme == "tg" and parsed.netloc.lower() == "openmessage":
        params = parse_qs(parsed.query)
        message_ids = params.get("message_id") or params.get("msg_id")
        if not message_ids:
            raise ValueError("Tautan tidak memiliki message_id.")
        message_id = int(message_ids[0])
        user_ids = params.get("user_id")
        chat_ids = params.get("chat_id")
        if user_ids:
            peer = int(user_ids[0])
        elif chat_ids:
            peer = int(chat_ids[0])
        else:
            raise ValueError("Tautan openmessage harus memiliki user_id atau chat_id.")
        return peer, message_id

    if parsed.scheme not in ("https", "http") or parsed.netloc.lower() not in (
        "t.me", "www.t.me", "telegram.me", "www.telegram.me"
    ):
        raise ValueError("Format tautan Telegram tidak didukung.")

    parts = [part for part in parsed.path.split("/") if part]
    if parts and parts[0] == "c":
        if len(parts) < 3:
            raise ValueError("Tautan pesan grup/channel tidak lengkap.")
        return int("-100" + parts[1]), int(parts[-1])

    if len(parts) < 2:
        raise ValueError("Tautan belum menunjuk ke pesan tertentu.")
    return parts[0], int(parts[-1])


async def nyolongnih(client, message):
    ggl = await EMO.GAGAL(client)
    prs = await EMO.PROSES(client)
    try:
        link = get_arg(message)
        if not link:
            return await message.edit(f"{ggl}**Masukkan tautan pesan Telegram yang valid.**")

        await message.edit(f"{prs}Mengambil pesan Telegram...")
        peer, message_id = _parse_message_link(link)
        source = await client.get_messages(peer, message_id)
        if not source or getattr(source, "empty", False) or not source.id:
            return await message.edit(
                f"{ggl}**Pesan tidak ditemukan atau akun tidak memiliki akses ke pesan tersebut.**"
            )

        # Message.copy mempertahankan tipe media, caption, entities, dan metadata yang didukung Telegram.
        await source.copy(message.chat.id)
        await message.delete()

    except ValueError as error:
        return await message.edit(f"{ggl}**{str(error)}**")
    except RPCError as error:
        return await message.edit(
            f"{ggl}**Telegram menolak akses/salin pesan:** <code>{str(error)[:500]}</code>"
        )
    except Exception as error:
        try:
            return await message.edit(
                f"{ggl}**Gagal menyalin pesan:** <code>{str(error)[:500]}</code>"
            )
        except Exception:
            return await message.reply_text(str(error)[:1000])


@PY.UBOT("copy")
async def _(client, message):
    await nyolongnih(client, message)
