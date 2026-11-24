import os
import tempfile
from urllib.parse import parse_qs, urlparse

from pyrogram.errors import RPCError

from PyroUbot import *

__MODULE__ = "ᴄᴏᴘʏ"
__HELP__ = """
<blockquote>Bantuan Untuk Copy

Perintah: <code>{0}copy</code> [tautan_pesan_telegram]
Mengunduh pesan Telegram dari tautan publik, grup/channel privat, atau tautan pesan pribadi seperti:
<code>tg://openmessage?user_id=8309861951&message_id=43184</code>

Media dikirim ulang sebagai berkas. Pesan teks dikemas menjadi file .txt.
Berkas sementara otomatis dihapus setelah proses pengiriman selesai.</blockquote>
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


def _source_filename(source):
    """Get a safe filename from the media, with a sensible fallback."""
    for media_name in (
        "document", "video", "audio", "voice", "animation",
        "video_note", "sticker", "photo"
    ):
        media = getattr(source, media_name, None)
        if media:
            name = getattr(media, "file_name", None)
            if name:
                return os.path.basename(name)

            extensions = {
                "photo": ".jpg",
                "video": ".mp4",
                "audio": ".mp3",
                "voice": ".ogg",
                "animation": ".mp4",
                "video_note": ".mp4",
                "sticker": ".webp",
            }
            return f"telegram_message_{source.id}{extensions.get(media_name, '.bin')}"

    return f"telegram_message_{source.id}.bin"


async def nyolongnih(client, message):
    ggl = await EMO.GAGAL(client)
    prs = await EMO.PROSES(client)

    try:
        link = get_arg(message)
        if not link:
            return await message.edit(f"{ggl}**Masukkan tautan pesan Telegram yang valid.**")

        await message.edit(f"{prs}Mengambil dan mengunduh pesan Telegram...")
        peer, message_id = _parse_message_link(link)
        source = await client.get_messages(peer, message_id)
        if not source or getattr(source, "empty", False) or not source.id:
            return await message.edit(
                f"{ggl}**Pesan tidak ditemukan atau akun tidak memiliki akses ke pesan tersebut.**"
            )

        # Semua file dibuat di direktori sementara. TemporaryDirectory akan
        # membersihkannya, termasuk ketika proses upload mengalami kegagalan.
        with tempfile.TemporaryDirectory(prefix="katsu_copy_") as temp_dir:
            if source.media:
                filename = _source_filename(source)
                local_path = os.path.join(temp_dir, filename)
                downloaded_path = await source.download(file_name=local_path)
                if not downloaded_path or not os.path.isfile(downloaded_path):
                    raise RuntimeError("Pesan berhasil ditemukan, tetapi berkas gagal diunduh.")

                await client.send_document(
                    chat_id=message.chat.id,
                    document=downloaded_path,
                    caption=source.caption or None,
                    caption_entities=source.caption_entities or None,
                )
            else:
                # Pesan teks tidak memiliki media untuk diunduh; simpan isi
                # pesan sebagai .txt lalu kirim dengan alur upload yang sama.
                text_content = source.text or source.caption
                if not text_content:
                    raise ValueError("Pesan ini tidak memiliki teks atau media yang dapat diunduh.")

                local_path = os.path.join(
                    temp_dir, f"telegram_message_{source.id}.txt"
                )
                with open(local_path, "w", encoding="utf-8") as file:
                    file.write(text_content)

                await client.send_document(
                    chat_id=message.chat.id,
                    document=local_path,
                    caption=f"Salinan pesan teks (ID: {source.id})",
                )

        # Hapus perintah hanya setelah berkas berhasil dikirim.
        await message.delete()

    except ValueError as error:
        return await message.edit(f"{ggl}**{str(error)}**")
    except RPCError as error:
        return await message.edit(
            f"{ggl}**Telegram menolak akses/pengiriman pesan:** <code>{str(error)[:500]}</code>"
        )
    except Exception as error:
        try:
            return await message.edit(
                f"{ggl}**Gagal mengunduh atau mengirim pesan:** <code>{str(error)[:500]}</code>"
            )
        except Exception:
            return await message.reply_text(str(error)[:1000])


@PY.UBOT("copy")
async def _(client, message):
    await nyolongnih(client, message)
