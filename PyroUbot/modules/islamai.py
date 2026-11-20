from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Islam AI alias"
__HELP__ = """
<blockquote><b>Islam AI alias</b>
• <code>{0}islamai [pesan]</code>

Alias percakapan lokal Katsu. Untuk hukum atau keputusan agama, verifikasi kepada sumber dan ahli tepercaya; bot bukan otoritas agama.
Konteks percakapan dibagikan dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("islamai")
@PY.TOP_CMD
async def islamai_local(client, message):
    await katsu_chat(client, message)

