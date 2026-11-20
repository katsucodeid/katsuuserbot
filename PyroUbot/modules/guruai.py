from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Guru AI alias"
__HELP__ = """
<blockquote><b>Guru AI alias</b>
• <code>{0}guruai [pesan]</code>

Perintah .guruai [pesan]. Alias percakapan lokal Katsu untuk tanya jawab umum.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("guruai")
@PY.TOP_CMD
async def guruai_local(client, message):
    await katsu_chat(client, message)
