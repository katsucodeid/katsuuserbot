from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Duck AI alias"
__HELP__ = """
<blockquote><b>Duck AI alias</b>
• <code>{0}duckai [pesan]</code>

Perintah .duckai [pesan]. Alias percakapan lokal Katsu; tidak memakai API Duck AI.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("duckai")
@PY.TOP_CMD
async def duckai_local(client, message):
    await katsu_chat(client, message)
