from PyroUbot import *
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Bing Chat alias"
__HELP__ = """
<blockquote><b>Bing Chat alias</b>
• <code>{0}bing [pesan]</code>

Perintah .bing [pesan]. Alias percakapan lokal Katsu; tidak menjalankan pencarian Bing atau mengambil berita langsung.
Konteks percakapan dibagikan dengan .chat, .ai, dan .ask.
</blockquote>
"""


@PY.UBOT("bing")
@PY.TOP_CMD
async def bing_local(client, message):
    await katsu_chat(client, message)
