from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Dukun AI alias"
__HELP__ = """
<blockquote><b>Dukun AI alias</b>
• <code>{0}dukunai [pesan]</code>

Alias obrolan hiburan lokal Katsu; bukan ramalan atau prediksi nyata.
Konteks percakapan dibagikan dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("dukunai")
@PY.TOP_CMD
async def dukunai_local(client, message):
    await katsu_chat(client, message)

