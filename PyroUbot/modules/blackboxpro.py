from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Blackbox Pro alias"
__HELP__ = """
<blockquote><b>Blackbox Pro alias</b>
• <code>{0}blackboxpro [pesan]</code>

Perintah .blackboxpro [pesan]. Alias percakapan lokal Katsu; bukan layanan Blackbox Pro.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("blackboxpro")
@PY.TOP_CMD
async def blackboxpro_local(client, message):
    await katsu_chat(client, message)
