from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Turbo GPT alias"
__HELP__ = """
<blockquote><b>Turbo GPT alias</b>
• <code>{0}turbo [pesan]</code>

Alias percakapan lokal Katsu; bukan layanan TurboGPT.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("turbo")
@PY.TOP_CMD
async def turbo_local(client, message):
    await katsu_chat(client, message)
