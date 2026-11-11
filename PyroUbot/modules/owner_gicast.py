import asyncio
import os

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.errors import FloodWait

from PyroUbot import OWNER_ID, OWNER_IDS, ubot


__MODULE__ = "owner_gicast"
__HELP__ = """
<b>⦪ bantuan owner gicast ⦫</b>

<blockquote><b>⎆ perintah khusus owner:
ᚗ <code>{0}gicast</code> [teks/reply]
⊷ owner mengirim pesan ke semua grup yang dijoin semua akun userbot aktif

ᚗ <code>{0}kepogrup</code>
⊷ owner melihat daftar nama grup yang dijoin semua akun userbot aktif</b></blockquote>
"""

_OWNER_GICAST_PROGRESS = set()
_OWNER_KEPOGRUP_PROGRESS = set()
_GROUP_TYPES = (ChatType.GROUP, ChatType.SUPERGROUP)
_OWNER_COMMAND_KEY = "owner-global-command"


async def _collect_joined_groups(client):
    groups = []
    async for dialog in client.get_dialogs():
        chat = dialog.chat
        if chat and chat.type in _GROUP_TYPES:
            groups.append(chat)
    return groups


def _get_active_userbot_clients():
    return [client for client in ubot._ubot if client.me and client.me.id not in OWNER_IDS]


async def _send_long_message(message, text):
    chunks = []
    current = ""
    for line in text.splitlines():
        if len(current) + len(line) + 1 > 3500:
            chunks.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        chunks.append(current)

    if not chunks:
        return await message.reply_text(text)

    first = await message.reply_text(chunks[0])
    for chunk in chunks[1:]:
        await message.reply_text(chunk)
    return first


async def _build_gicast_payload(source_client, reply, text):
    if not reply and text:
        return {"type": "text", "text": text, "media_path": None}

    if reply.text:
        return {"type": "text", "text": reply.text, "media_path": None}

    caption = reply.caption or ""
    media_path = None
    if reply.photo:
        media_path = await source_client.download_media(reply)
        return {"type": "photo", "media_path": media_path, "caption": caption}
    if reply.video:
        media_path = await source_client.download_media(reply)
        return {"type": "video", "media_path": media_path, "caption": caption}
    if reply.document:
        media_path = await source_client.download_media(reply)
        return {"type": "document", "media_path": media_path, "caption": caption}
    if reply.animation:
        media_path = await source_client.download_media(reply)
        return {"type": "animation", "media_path": media_path, "caption": caption}
    if reply.audio:
        media_path = await source_client.download_media(reply)
        return {"type": "audio", "media_path": media_path, "caption": caption}
    if reply.voice:
        media_path = await source_client.download_media(reply)
        return {"type": "voice", "media_path": media_path, "caption": caption}
    if reply.sticker:
        media_path = await source_client.download_media(reply)
        return {"type": "sticker", "media_path": media_path}
    if reply.video_note:
        media_path = await source_client.download_media(reply)
        return {"type": "video_note", "media_path": media_path}

    return {"type": "text", "text": caption or "jenis pesan ini belum didukung gicast.", "media_path": None}


async def _send_gicast_payload(client, chat_id, payload):
    payload_type = payload["type"]
    if payload_type == "text":
        return await client.send_message(chat_id, payload["text"])
    if payload_type == "photo":
        return await client.send_photo(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "video":
        return await client.send_video(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "document":
        return await client.send_document(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "animation":
        return await client.send_animation(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "audio":
        return await client.send_audio(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "voice":
        return await client.send_voice(chat_id, payload["media_path"], caption=payload.get("caption"))
    if payload_type == "sticker":
        return await client.send_sticker(chat_id, payload["media_path"])
    if payload_type == "video_note":
        return await client.send_video_note(chat_id, payload["media_path"])
    raise ValueError("payload gicast tidak valid")


async def _run_client_gicast(client, payload):
    done = 0
    failed = 0
    groups = await _collect_joined_groups(client)

    for chat in groups:
        try:
            await _send_gicast_payload(client, chat.id, payload)
            done += 1
            await asyncio.sleep(0.5)
        except FloodWait as error:
            await asyncio.sleep(error.value)
            try:
                await _send_gicast_payload(client, chat.id, payload)
                done += 1
            except Exception:
                failed += 1
        except Exception:
            failed += 1

    return {"client": client, "groups": len(groups), "done": done, "failed": failed}


@ubot.on_message(ubot.cmd_prefix("gicast") & filters.user(OWNER_IDS))
async def owner_gicast_handler(client, message):
    if _OWNER_COMMAND_KEY in _OWNER_GICAST_PROGRESS:
        return await message.reply_text("gicast global masih berjalan.")

    reply = message.reply_to_message
    text = " ".join(message.command[1:]) if len(message.command) > 1 else None
    if not reply and not text:
        return await message.reply_text("format: <code>gicast [teks]</code> atau reply pesan dengan <code>gicast</code>")

    clients = _get_active_userbot_clients()
    if not clients:
        return await message.reply_text("tidak ada akun userbot aktif selain akun owner.")

    _OWNER_GICAST_PROGRESS.add(_OWNER_COMMAND_KEY)
    status = await message.reply_text(
        f"memproses gicast global menggunakan <code>{len(clients)}</code> akun userbot..."
    )
    payload = None
    results = []

    try:
        payload = await _build_gicast_payload(client, reply, text)
        for ub_client in clients:
            results.append(await _run_client_gicast(ub_client, payload))
    finally:
        _OWNER_GICAST_PROGRESS.discard(_OWNER_COMMAND_KEY)
        if payload and payload.get("media_path") and os.path.exists(payload["media_path"]):
            os.remove(payload["media_path"])

    total_done = sum(result["done"] for result in results)
    total_failed = sum(result["failed"] for result in results)
    total_groups = sum(result["groups"] for result in results)
    lines = [
        "<b>gicast global selesai</b>",
        f"akun userbot: <code>{len(results)}</code>",
        f"total grup: <code>{total_groups}</code>",
        f"berhasil: <code>{total_done}</code>",
        f"gagal: <code>{total_failed}</code>",
        "",
        "<b>rincian akun:</b>",
    ]
    for index, result in enumerate(results, 1):
        ub_client = result["client"]
        lines.append(
            f"{index}. {ub_client.me.mention} (<code>{ub_client.me.id}</code>) "
            f"- grup: <code>{result['groups']}</code>, "
            f"berhasil: <code>{result['done']}</code>, "
            f"gagal: <code>{result['failed']}</code>"
        )

    result_text = "\n".join(lines)
    if len(result_text) <= 3500:
        return await status.edit(result_text)

    await status.delete()
    return await _send_long_message(message, result_text)


@ubot.on_message(ubot.cmd_prefix("kepogrup") & filters.user(OWNER_ID))
async def owner_group_list_handler(client, message):
    if _OWNER_COMMAND_KEY in _OWNER_KEPOGRUP_PROGRESS:
        return await message.reply_text("kepogrup global masih berjalan.")

    clients = _get_active_userbot_clients()
    if not clients:
        return await message.reply_text("tidak ada akun userbot aktif selain akun owner.")

    _OWNER_KEPOGRUP_PROGRESS.add(_OWNER_COMMAND_KEY)
    status = await message.reply_text(
        f"mengambil daftar grup dari <code>{len(clients)}</code> akun userbot..."
    )

    try:
        lines = [
            "<b>daftar grup yang dijoin semua akun userbot</b>",
            f"total akun userbot: <code>{len(clients)}</code>",
            "",
        ]
        total_groups = 0
        for client_index, ub_client in enumerate(clients, 1):
            groups = await _collect_joined_groups(ub_client)
            total_groups += len(groups)
            lines.extend(
                [
                    f"<b>{client_index}. {ub_client.me.mention} (<code>{ub_client.me.id}</code>)</b>",
                    f"total grup: <code>{len(groups)}</code>",
                ]
            )
            if groups:
                for group_index, chat in enumerate(groups, 1):
                    username = f" (@{chat.username})" if getattr(chat, "username", None) else ""
                    title = chat.title or "Tanpa nama"
                    lines.append(f"  {group_index}. {title}{username} - <code>{chat.id}</code>")
            else:
                lines.append("  tidak join grup manapun.")
            lines.append("")

        lines.insert(2, f"total grup semua akun: <code>{total_groups}</code>")
    finally:
        _OWNER_KEPOGRUP_PROGRESS.discard(_OWNER_COMMAND_KEY)

    await status.delete()
    return await _send_long_message(message, "\n".join(lines))
