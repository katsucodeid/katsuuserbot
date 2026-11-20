from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Blackbox alias"
__HELP__ = """
<blockquote><b>Blackbox alias</b>
• <code>{0}blackbox [pesan]</code>

Perintah .blackbox [pesan]. Alias percakapan lokal Katsu untuk diskusi pemrograman; bukan layanan Blackbox AI.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("blackbox")
@PY.TOP_CMD
async def blackbox_local(client, message):
    await katsu_chat(client, message)
