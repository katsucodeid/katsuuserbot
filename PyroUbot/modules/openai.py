from PyroUbot import PY
from PyroUbot.modules.chat_animation import katsu_chat


__MODULE__ = "ask Katsu"
__HELP__ = """
<blockquote><b>Tanya Katsu</b>
• <code>{0}ask [pertanyaan]</code> — ajukan pertanyaan atau mulai diskusi.
Katsu memakai mesin percakapan lokal yang sama dengan .chat dan .ai.
</blockquote>
"""


@PY.UBOT("ask")
async def ask_katsu(client, message):
    await katsu_chat(client, message)
