from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Luna AI alias"
__HELP__ = """
<blockquote><b>Luna AI alias</b>
• <code>{0}luna [pesan]</code>

Perintah .luna [pesan]. Alias percakapan lokal Katsu; tidak menggunakan Gemini atau menyimpan API key.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("luna")
@PY.TOP_CMD
async def luna_local(client, message):
    await katsu_chat(client, message)
