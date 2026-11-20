from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Aoyo AI alias"
__HELP__ = """
<blockquote><b>Aoyo AI alias</b>
• <code>{0}aoyo [pesan]</code>

Alias percakapan lokal Katsu; tidak melakukan pencarian informasi web secara langsung.
Konteks percakapan dibagikan dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("aoyo")
@PY.TOP_CMD
async def aoyo_local(client, message):
    await katsu_chat(client, message)

