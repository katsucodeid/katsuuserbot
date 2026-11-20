from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Simi AI alias"
__HELP__ = """
<blockquote><b>Simi AI alias</b>
• <code>{0}simi [pesan]</code>

Alias percakapan lokal Katsu; tidak memakai API SimSimi.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("simi")
@PY.TOP_CMD
async def simi_local(client, message):
    await katsu_chat(client, message)
