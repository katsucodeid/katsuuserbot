from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Lumin AI alias"
__HELP__ = """
<blockquote><b>Lumin AI alias</b>
• <code>{0}lumin [pesan]</code>

Perintah .lumin [pesan]. Alias percakapan lokal Katsu; tidak memakai API LuminAI.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("lumin")
@PY.TOP_CMD
async def lumin_local(client, message):
    await katsu_chat(client, message)
