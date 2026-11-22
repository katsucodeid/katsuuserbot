"""Cute Momo text animation command."""

import asyncio

from PyroUbot import *


__MODULE__ = "momo"
__HELP__ = """
<blockquote><b>🐰 Momo — animasi teks lucu</b>

<code>{0}momo</code> — jalankan cerita animasi Momo si kelinci kecil.
Setiap adegan akan diperbarui pada satu pesan yang sama.

<code>{0}momo2</code> — Momo versi kocak dan ngeselin, punya cerita kentang goreng.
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


MOMO2_FRAMES = [
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n ( •̀ᴗ•́ )\\n /づ📢</pre>Hei! Hei! Kamu! Ada pengumuman penting!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (๑•̀ㅂ•́)و✧\\n /づ📢</pre>Jangan ke mana-mana. Ini serius banget!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (¬_¬ )\\n /づ...</pre>Jadi... kamu punya kentang goreng?",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (☆▽☆)\\n  🍟🍟🍟</pre>WAAAAH ADA! MOMO PINJAM SATU YA!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (๑´ڡ`๑)\\n  🍟</pre><i>KREK KREK KREK</i> ...enak banget!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (⊙_⊙)\\n  . . .</pre>Lho? Kok tinggal satu? Perasaan tadi banyak...",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (¬‿¬)\\n  🍟</pre>Tenang, aku nggak makan kok. Ini kentangnya yang menghilang sendiri.",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\\n\\n<pre> (\\\\_/)\\n (ᵔᴥᵔ)\\n /づ💨</pre>Oke dadah! Makasih traktirannya, bestie! 😭🤣",
]


@PY.UBOT("momo2")
@PY.TOP_CMD
async def momo2_animation(client, message):
    """Play Momo’s cheeky potato-snatching story in one edited message."""
    animation = None
    try:
        if message.from_user and message.from_user.id == client.me.id:
            animation = message
            await animation.edit_text(MOMO2_FRAMES[0], disable_web_page_preview=True)
        else:
            animation = await message.reply_text(
                MOMO2_FRAMES[0], disable_web_page_preview=True
            )

        for frame in MOMO2_FRAMES[1:]:
            await asyncio.sleep(1.35)
            await animation.edit_text(frame, disable_web_page_preview=True)

        await asyncio.sleep(0.7)
        await animation.edit_text(
            MOMO2_FRAMES[-1] + "\\n\\n<i>Ketik .momo2 kalau mau dijahilin lagi. Momo nggak kapok! 💗</i>",
            disable_web_page_preview=True,
        )
    except Exception as error:
        if animation is not None:
            try:
                await animation.edit_text(f"Animasi Momo2 terhenti: <code>{type(error).__name__}</code>")
            except Exception:
                pass
