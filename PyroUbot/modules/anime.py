from html import escape

from PyroUbot import *


__MODULE__ = "ᴀɴɪᴍᴇ"
__HELP__ = """
<b>⦪ ʙᴀɴᴛᴜᴀɴ ᴜɴᴛᴜᴋ ᴀɴɪᴍᴇ ⦫</b>
<blockquote><b>Perintah:
• <code>{0}wall</code> — gambar anime acak.
• <code>{0}waifu</code> — gambar waifu acak.

Gambar SFW disediakan oleh NEKOSBEST dengan informasi sumber/artist bila tersedia.
</b></blockquote>
"""


@PY.UBOT("wall|waifu")
async def anime_cmd(client, message):
    status = await message.reply_text("🖼️ Sedang mencari gambar anime...")
    try:
        if message.command[0].lower() == "wall":
            result = await API.anime_image("neko")
        else:
            result = await API.waifu()

        image_url = result.get("url")
        if not image_url:
            raise RuntimeError("URL gambar tidak tersedia.")

        artist = result.get("artist_name")
        source = result.get("source_url")
        caption = "✨ <b>Anime image by Katsu</b>"
        if artist:
            caption += f"\nArtist: <b>{escape(artist)}</b>"
        if source and source.startswith(("https://", "http://")):
            caption += f'\n<a href="{escape(source, quote=True)}">Sumber karya</a>'
        caption += "\n<i>Source: NEKOSBEST API</i>"

        await client.send_photo(
            message.chat.id,
            photo=image_url,
            caption=caption,
            reply_to_message_id=message.id,
        )
        await status.delete()
    except Exception as error:
        await status.edit_text(
            f"❌ Gagal mengambil gambar anime: <code>{escape(str(error)[:300])}</code>"
        )
