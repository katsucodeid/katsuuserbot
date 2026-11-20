from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Bard AI alias"
__HELP__ = """
<blockquote><b>Bard AI alias</b>
• <code>{0}bard [pesan]</code>

Perintah .bard [pesan]. Alias percakapan lokal Katsu; tidak terhubung ke Google Bard/Gemini.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("bard")
@PY.TOP_CMD
async def bard_local(client, message):
    await katsu_chat(client, message)
