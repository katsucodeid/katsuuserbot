from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Claude alias"
__HELP__ = """
<blockquote><b>Claude alias</b>
• <code>{0}claude [pesan]</code>

Perintah .claude [pesan]. Alias percakapan lokal Katsu; tidak memakai layanan Claude.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("claude")
@PY.TOP_CMD
async def claude_local(client, message):
    await katsu_chat(client, message)
