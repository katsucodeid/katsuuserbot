"""Cute Momo text animation command."""

import asyncio

from PyroUbot import *


__MODULE__ = "momo"
__HELP__ = """
<blockquote><b>🐰 Momo — animasi teks lucu</b>

<code>{0}momo</code> — jalankan cerita animasi Momo si kelinci kecil.
Setiap adegan akan diperbarui pada satu pesan yang sama.
</blockquote>
"""


MOMO_FRAMES = [
    "🐰 <b>MOMO'S LITTLE ADVENTURE</b>\n\n<pre> (\\_/)\n (๑•ᴗ•๑)\n /づ🍪</pre>\nMomo menemukan sebuah kue!",
    "🐰 <b>MOMO'S LITTLE ADVENTURE</b>\n\n<pre> (\\_/)\n (๑˃ᴗ˂๑)\n /づ🍪</pre>\nWahhh! Kue kesukaannya!",
    "🐰 <b>MOMO'S LITTLE ADVENTURE</b>\n\n<pre> (\\_/)\n (⊙﹏⊙)\n   🍪</pre>\nEH?! Kuennya jatuh! 😱",
    "🐰 <b>MOMO'S LITTLE ADVENTURE</b>\n\n<pre> (\\_/)\n (ಥ﹏ಥ)\n /づ🥺</pre>\nMomo sedih sekali... hiks.",
    "🐰 <b>MOMO'S LITTLE ADVENTURE</b>\n\n<pre> (\\_/)\n (¬‿¬)\n /づ🍪</pre>\nTAPI... ternyata punya cadangan! HEHE! 🤣",
]


@PY.UBOT("momo")
@PY.TOP_CMD
async def momo_animation(client, message):
    """Play Momo's story by editing one message instead of spamming chat."""
    animation = None
    try:
        if message.from_user and message.from_user.id == client.me.id:
            animation = message
        else:
            animation = await message.reply_text(MOMO_FRAMES[0])

        for frame in MOMO_FRAMES[1:]:
            await asyncio.sleep(1.25)
            await animation.edit_text(frame, disable_web_page_preview=True)

        await asyncio.sleep(0.8)
        await animation.edit_text(
            MOMO_FRAMES[-1] + "\n\n<i>Ketik .momo lagi untuk mengulang! 💗</i>",
            disable_web_page_preview=True,
        )
    except Exception as error:
        # Avoid leaving a half-played animation if Telegram rejects an edit.
        try:
            if animation is None:
                raise RuntimeError("Pesan animasi belum berhasil dibuat.")
            await animation.edit_text(
                f"Animasi Momo terhenti: <code>{type(error).__name__}</code>"
            )
        except Exception:
            pass
