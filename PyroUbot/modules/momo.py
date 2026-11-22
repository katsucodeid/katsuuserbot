"""Cute Momo text animation command."""

import asyncio
import random
from html import escape

from PyroUbot import *


__MODULE__ = "momo"
__HELP__ = """
<blockquote><b>🐰 Momo — animasi teks lucu</b>

<code>{0}momo</code> — jalankan cerita animasi Momo si kelinci kecil.
Setiap adegan akan diperbarui pada satu pesan yang sama.

<code>{0}momo2</code> — Momo versi kocak dan ngeselin, punya cerita kentang goreng.
<code>{0}wlc</code> — Si Kucing Pemalu menyambut anggota baru (balas pesan layanan anggota bergabung).\n<code>{0}autowlc</code> — aktif/nonaktifkan sambutan otomatis anggota baru di grup.\n<code>{0}autowlc on</code> / <code>{0}autowlc off</code> — atur status sambutan otomatis.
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
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n(⁄ ⁄•⁄ω⁄•⁄ ⁄)\n  > 🍃</pre>A-ada orang baru...? Jangan lihat aku dulu... 😳",
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n(,,>﹏<,,)\n  /づ🌸</pre>E-eh... halo! Selamat datang di grup ini...\n<i>(bersembunyi di balik bunga)</i>",
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n( •̀ д •́ )\n  🍪</pre>JANGAN SALAH PAHAM! Aku menyambutmu\nkarena disuruh admin, bukan karena senang!",
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n(⁄ ⁄>⁄ ▽ ⁄<⁄ ⁄)\n  🍪</pre>Ini... ambil biskuitnya.\nTapi jangan bilang siapa-siapa kalau aku baik. 😤",
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n(¬///¬)\n  🧹</pre>Peraturan grup: dilarang bikin aku malu!\nKalau ketahuan, aku akan... akan... mute diriku sendiri!",
    "🐱 <b>SI KUCING PEMALU</b>\n\n<pre> /\\_/\\\n(๑•̀ᗝ•́)૭\n  💨</pre>UDAH! SELAMAT DATANG!!\nAku pergi dulu sebelum mukaku makin merah! 🙈",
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
                "🐱 <b>Si Kucing Pemalu</b>\nBalas pesan layanan <i>anggota bergabung</i> dengan <code>.wlc</code> agar aku bisa menyambutnya. 🙈"
            )
            return

        members = getattr(reply, "new_chat_members", None) or []
        if not members and getattr(reply, "from_user", None):
            members = [reply.from_user]
        if not members:
            await message.reply_text(
                "Aku nggak menemukan anggota baru di pesan yang kamu balas.\n<i>Balas notifikasi anggota baru, ya!</i> 🐾"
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
            frames[-1] + "\n\n<i>Jangan lupa sapa anggota baru... atau biarkan aku yang malu lagi. 😾</i>",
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


# Auto welcome state and randomized welcome lines, persisted per userbot account.
AUTOWLC_CHATS = set()
AUTOWLC_LOADED = set()
AUTOWLC_RECENT = {}


async def _load_autowlc_chats(client):
    owner_id = client.me.id
    if owner_id not in AUTOWLC_LOADED:
        stored = await get_list_from_vars(owner_id, "AUTOWLC_GROUPS", query="autowlc")
        AUTOWLC_CHATS.update((owner_id, chat_id) for chat_id in stored)
        AUTOWLC_LOADED.add(owner_id)


AUTOWLC_LINES = [
    "Jangan cuma jadi pajangan grup ya, wajib nimbrung! 😼",
    "Ayo say hi! Grup ini bukan museum, jangan cuma lihat-lihat. 🤣",
    "Silakan nimbrung, minimal kirim titik biar kami tahu kamu bukan bot. 👀",
    "Selamat datang! Jangan malu-malu, yang malu cuma aku. 😳",
    "Ayo ngobrol! Kalau cuma jadi silent reader, nanti kucing ini ngambek. 😾",
    "Tunjukkan eksistensimu! Satu emoji juga diterima, asal bukan emoji utang. 😂",
    "Jangan kabur setelah masuk. Ini grup, bukan lift. 🛗",
    "Nimbrung ya! Kami ramah kok... kecuali kalau rebutan gorengan. 🍟",
    "Perkenalkan diri dulu, jangan bikin kami main tebak-tebakan. 🕵️",
    "Ayo ramaikan chat! Keyboard-mu masih berfungsi, kan? 😹",
    "Selamat bergabung! Dilarang jadi hantu gentayangan di daftar anggota. 👻",
    "Jangan cuma membaca dari kejauhan, sini merapat! 🐾",
    "Satu pesan darimu bisa mengubah grup ini. Atau minimal mengganggu admin. 🤭",
    "Nimbrung sekarang sebelum kucing ini mengadakan konferensi pers. 🎤",
    "Ayo ngobrol, jangan jaim. Di sini yang penting nyambung, bukan nyaring. 😹",
]

AUTOWLC_FRAMES = [
    "<pre>   /\\_/\\\n  ( o.o )\n   > ^ <</pre>Eh? Eh?! Ada yang masuk?!",
    "<pre>   /\\_/\\\n  ( o.o )\n   > ^ <</pre>HALO HALO! Selamat datang, {name}! 🐾",
    "<pre>   /\\_/\\\n  ( o.o )\n   > ^ <</pre>{line}",
    "<pre>   /\\_/\\\n  ( o.o )\n   > ^ <</pre>Jangan cuma numpang lewat yaaa... aku awasi dari sini. 👁️",
]


def _autowlc_text(name, line, frame):
    return "<b>🐱 SI KUCING PENYAMBUT</b>\n\n" + frame.format(
        name=name,
        line=line,
    )


@PY.UBOT("autowlc")
@PY.TOP_CMD
async def toggle_auto_welcome(client, message):
    """Enable or disable automatic welcome in the current group."""
    chat = message.chat
    chat_type = getattr(chat.type, "value", str(chat.type)).lower() if chat else ""
    if not chat or chat_type not in ("group", "supergroup"):
        await message.reply_text(
            "Perintah <code>.autowlc</code> hanya bisa digunakan di grup."
        )
        return

    if not message.from_user:
        await message.reply_text("Perintah ini harus dijalankan langsung oleh admin grup.")
        return

    try:
        member = await client.get_chat_member(chat.id, message.from_user.id)
        status = str(member.status).lower()
        if not any(role in status for role in ("owner", "administrator", "creator")):
            await message.reply_text(
                "Fitur ini hanya bisa diaktifkan atau dimatikan oleh admin grup. 😼"
            )
            return
    except Exception:
        await message.reply_text(
            "Aku nggak bisa memeriksa status adminmu. Pastikan bot punya akses yang diperlukan."
        )
        return

    await _load_autowlc_chats(client)
    chat_key = (client.me.id, chat.id)
    enabled = chat_key in AUTOWLC_CHATS
    args = getattr(message, "command", []) or []
    action = args[1].lower() if len(args) > 1 else ""

    if action in ("on", "aktif", "enable"):
        enabled = False
    elif action in ("off", "mati", "disable"):
        enabled = True

    if enabled:
        AUTOWLC_CHATS.discard(chat_key)
        await remove_from_vars(
            client.me.id, "AUTOWLC_GROUPS", chat.id, query="autowlc"
        )
        await message.reply_text("😿 Auto welcome dimatikan. Si kucing kembali rebahan.")
    else:
        AUTOWLC_CHATS.add(chat_key)
        stored = await get_list_from_vars(
            client.me.id, "AUTOWLC_GROUPS", query="autowlc"
        )
        if chat.id not in stored:
            await add_to_vars(
                client.me.id, "AUTOWLC_GROUPS", chat.id, query="autowlc"
            )
        await message.reply_text(
            "😼 <b>Auto welcome aktif!</b>\n"
            "Setiap anggota baru akan disambut otomatis.\n"
            "Gunakan <code>.autowlc off</code> untuk mematikannya."
        )


AUTOWLC_SENT = {}


async def _send_autowlc_welcome(client, chat_id, user, reply_message=None):
    """Send one welcome per joining user, regardless of how Telegram reports the join."""
    if not user or user.id == client.me.id:
        return

    now = asyncio.get_running_loop().time()
    sent_key = (client.me.id, chat_id, user.id)
    last_sent = AUTOWLC_SENT.get(sent_key)
    if last_sent is not None and now - last_sent < 60:
        return
    AUTOWLC_SENT[sent_key] = now

    # Keep this short-lived deduplication cache bounded.
    for key, timestamp in list(AUTOWLC_SENT.items()):
        if now - timestamp > 300:
            AUTOWLC_SENT.pop(key, None)

    display_name = escape(user.first_name or "teman baru")
    mention = f'<a href="tg://user?id={user.id}">{display_name}</a>'
    recent_key = (client.me.id, chat_id)
    previous_line = AUTOWLC_RECENT.get(recent_key)
    choices = [line for line in AUTOWLC_LINES if line != previous_line]
    line = random.choice(choices or AUTOWLC_LINES)
    AUTOWLC_RECENT[recent_key] = line

    try:
        send = reply_message.reply_text if reply_message else client.send_message
        target = None if reply_message else chat_id
        first_frame = _autowlc_text(mention, line, AUTOWLC_FRAMES[0])
        if reply_message:
            animation = await send(first_frame, disable_web_page_preview=True)
        else:
            animation = await send(target, first_frame, disable_web_page_preview=True)

        for frame in AUTOWLC_FRAMES[1:]:
            await asyncio.sleep(0.9)
            await animation.edit_text(
                _autowlc_text(mention, line, frame),
                disable_web_page_preview=True,
            )
    except Exception:
        # Do not block other member updates if one greeting cannot be sent.
        return


@PY.UBOT(filters.group & filters.service)
async def automatic_shy_cat_welcome(client, message):
    """Handle members added directly or by Telegram service messages."""
    await _load_autowlc_chats(client)
    if not message.chat or (client.me.id, message.chat.id) not in AUTOWLC_CHATS:
        return

    members = getattr(message, "new_chat_members", None) or []
    for user in members:
        await _send_autowlc_welcome(
            client,
            message.chat.id,
            user,
            reply_message=message,
        )


@ubot.on_chat_member_updated()
async def automatic_shy_cat_welcome_member_update(client, update):
    """Handle join-request approvals, which arrive as member-status updates."""
    chat = getattr(update, "chat", None)
    if not chat or getattr(chat.type, "value", str(chat.type)).lower() not in (
        "group",
        "supergroup",
    ):
        return

    await _load_autowlc_chats(client)
    if (client.me.id, chat.id) not in AUTOWLC_CHATS:
        return

    old_member = getattr(update, "old_chat_member", None)
    new_member = getattr(update, "new_chat_member", None)
    if not new_member:
        return

    old_status = getattr(getattr(old_member, "status", None), "value", str(getattr(old_member, "status", ""))).lower()
    new_status = getattr(getattr(new_member, "status", None), "value", str(getattr(new_member, "status", ""))).lower()

    # A newly accepted request changes the user from left to a group member.
    # Ignore promotions and other changes for users who were already inside.
    active_statuses = {"member", "administrator", "owner", "creator"}
    inactive_statuses = {"", "left", "kicked", "banned"}
    if new_status not in active_statuses or old_status not in inactive_statuses:
        return

    user = getattr(new_member, "user", None)
    await _send_autowlc_welcome(client, chat.id, user)
