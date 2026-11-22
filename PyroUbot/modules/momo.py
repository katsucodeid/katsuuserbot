"""Cute Momo text animation command."""

import asyncio
from html import escape

from PyroUbot import *


__MODULE__ = "momo"
__HELP__ = """
<blockquote><b>🐰 Momo — animasi teks lucu</b>

<code>{0}momo</code> — jalankan cerita animasi Momo si kelinci kecil.
Setiap adegan akan diperbarui pada satu pesan yang sama.

<code>{0}momo2</code> — Momo versi kocak dan ngeselin, punya cerita kentang goreng.
<code>{0}wlc</code> — Si Kucing Pemalu menyambut anggota baru (balas pesan layanan anggota bergabung).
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
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n ( •̀ᴗ•́ )\n /づ📢</pre>Hei! Hei! Kamu! Ada pengumuman penting!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (๑•̀ㅂ•́)و✧\n /づ📢</pre>Jangan ke mana-mana. Ini serius banget!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (¬_¬ )\n /づ...</pre>Jadi... kamu punya kentang goreng?",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (☆▽☆)\n  🍟🍟🍟</pre>WAAAAH ADA! MOMO PINJAM SATU YA!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (๑´ڡ`๑)\n  🍟</pre><i>KREK KREK KREK</i> ...enak banget!",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (⊙_⊙)\n  . . .</pre>Lho? Kok tinggal satu? Perasaan tadi banyak...",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (¬‿¬)\n  🍟</pre>Tenang, aku nggak makan kok. Ini kentangnya yang menghilang sendiri.",
    "🐰 <b>MOMO MODE: SUPER NYEBELIN</b>\n\n<pre> (\\_/)\n (ᵔᴥᵔ)\n /づ💨</pre>Oke dadah! Makasih traktirannya, bestie! 😭🤣",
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
            MOMO2_FRAMES[-1] + "\n\n<i>Ketik .momo2 kalau mau dijahilin lagi. Momo nggak kapok! 💗</i>",
            disable_web_page_preview=True,
        )
    except Exception as error:
        if animation is not None:
            try:
                await animation.edit_text(f"Animasi Momo2 terhenti: <code>{type(error).__name__}</code>")
            except Exception:
                pass


# Si Kucing Pemalu — welcome animation
WLC_FRAMES = [
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n(⁄ ⁄•⁄ω⁄•⁄ ⁄)\\n  > 🍃</pre>A-ada orang baru...? Jangan lihat aku dulu... 😳",
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n(,,>﹏<,,)\\n  /づ🌸</pre>E-eh... halo! Selamat datang di grup ini...\\n<i>(bersembunyi di balik bunga)</i>",
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n( •̀ д •́ )\\n  🍪</pre>JANGAN SALAH PAHAM! Aku menyambutmu\\nkarena disuruh admin, bukan karena senang!",
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n(⁄ ⁄>⁄ ▽ ⁄<⁄ ⁄)\\n  🍪</pre>Ini... ambil biskuitnya.\\nTapi jangan bilang siapa-siapa kalau aku baik. 😤",
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n(¬///¬)\\n  🧹</pre>Peraturan grup: dilarang bikin aku malu!\\nKalau ketahuan, aku akan... akan... mute diriku sendiri!",
    "🐱 <b>SI KUCING PEMALU</b>\\n\\n<pre> /\\_/\\\\n(๑•̀ᗝ•́)૭\\n  💨</pre>UDAH! SELAMAT DATANG!!\\nAku pergi dulu sebelum mukaku makin merah! 🙈",
]


@PY.UBOT("wlc")
@PY.TOP_CMD
async def shy_cat_welcome(client, message):
    """Play the shy cat welcome animation when replying to a join service message."""
    animation = None
    try:
        reply = message.reply_to_message
        if not reply:
            await message.reply_text(
                "🐱 <b>Si Kucing Pemalu</b>\\nBalas pesan layanan <i>anggota bergabung</i> dengan <code>.wlc</code> agar aku bisa menyambutnya. 🙈"
            )
            return

        members = getattr(reply, "new_chat_members", None) or []
        if not members and getattr(reply, "from_user", None):
            members = [reply.from_user]
        if not members:
            await message.reply_text(
                "Aku nggak menemukan anggota baru di pesan yang kamu balas.\\n<i>Balas notifikasi anggota baru, ya!</i> 🐾"
            )
            return

        mentions = []
        for user in members[:10]:
            name = escape(user.first_name or "teman baru")
            mentions.append(f'<a href="tg://user?id={user.id}">{name}</a>')
        welcome_target = ", ".join(mentions)
        frames = [
            frame.replace("Selamat datang di grup ini...", f"Selamat datang, {welcome_target}!")
            for frame in WLC_FRAMES
        ]
        animation = await message.reply_text(frames[0], disable_web_page_preview=True)
        for frame in frames[1:]:
            await asyncio.sleep(1.25)
            await animation.edit_text(frame, disable_web_page_preview=True)
        await asyncio.sleep(0.7)
        await animation.edit_text(
            frames[-1] + "\\n\\n<i>Jangan lupa sapa anggota baru... atau biarkan aku yang malu lagi. 😾</i>",
            disable_web_page_preview=True,
        )
    except Exception as error:
        if animation is not None:
            try:
                await animation.edit_text(
                    f"Animasi Si Kucing Pemalu terhenti: <code>{type(error).__name__}</code>"
                )
            except Exception:
                pass
