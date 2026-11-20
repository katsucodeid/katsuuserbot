from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Joko AI alias"
__HELP__ = """
<blockquote><b>Joko AI alias</b>
• <code>{0}joko [pesan]</code>

Alias percakapan lokal Katsu. Balasan bahasa Jawa tidak dijamin karena layanan Joko pihak ketiga sudah dilepas.
Konteks percakapan dibagikan dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("joko")
@PY.TOP_CMD
async def joko_local(client, message):
    await katsu_chat(client, message)


@PY.BOT("joko")
async def joko_bot_local(client, message):
    await katsu_chat(client, message)

