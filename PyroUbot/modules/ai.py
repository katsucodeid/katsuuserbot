from PyroUbot import PY
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "Katsu AI"
__HELP__ = """
<blockquote><b>AI percakapan lokal Katsu</b>
• <code>{0}ai [pesan]</code> — ngobrol dengan Katsu.
• <code>{0}ai help</code> — panduan.
Konteks percakapan dibagikan dengan perintah .chat. Tidak memerlukan API key atau layanan AI berbayar.
</blockquote>
"""


@PY.UBOT("ai")
async def ubot_ai(client, message):
    await katsu_chat(client, message)


@PY.BOT("ai")
async def bot_ai(client, message):
    await katsu_chat(client, message)
