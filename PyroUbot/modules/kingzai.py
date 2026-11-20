from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Dewa AI alias"
__HELP__ = """
<blockquote><b>Dewa AI alias</b>
• <code>{0}dewaai [pesan]</code>

Alias percakapan lokal Katsu untuk diskusi umum dan pemrograman; bukan layanan DeepSeek pihak ketiga.
Konteks percakapan dibagikan dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("dewaai")
@PY.TOP_CMD
async def dewaai_local(client, message):
    await katsu_chat(client, message)

