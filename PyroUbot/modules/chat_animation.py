import asyncio
import random
import re

from PyroUbot import PY


__MODULE__ = "chat animasi"
__HELP__ = """
<b>💬 Chat Animasi Katsu</b>

<blockquote>
• <code>{0}chat</code> — sapa Katsu dan mulai obrolan.
• <code>{0}chat [pesan]</code> — ajak Katsu ngobrol.
• <code>{0}chat help</code> — lihat contoh topik.
• <code>{0}chat reset</code> — mulai percakapan dari awal.
</blockquote>

Katsu mengingat konteks obrolan singkat di chat ini, memberi respons sesuai topik,
dan menampilkan animasi mengetik. Percakapan tiap pengguna dipisahkan.
"""

GREETINGS = (
    "WOOO! Kamu datang! Aku Katsu. Ada cerita apa hari ini? 🐾",
    "Halooo! *muncul dari balik layar* Lagi pengin ngobrolin apa? ✨",
    "Yoo! Katsu online. Cerita santai, curhat, atau bahas hal random juga boleh. 🤖",
)

RESPONSES = (
    (r"\b(hai|halo|hello|hi|pagi|siang|sore|malam)\b",
     ["Halooo juga! Gimana kabarmu hari ini?", "YOOO! Senang kamu mampir. Hari ini ada cerita apa?"]),
    (r"\b(apa kabar|kabarmu|how are you)\b",
     ["Aku baik! Energi pixel-ku penuh. Kamu sendiri gimana? 🔋", "Baik dong. Tapi aku lebih penasaran, harimu berjalan gimana?"]),
    (r"\b(sedih|capek|lelah|bad mood|kesepian|stres|kecewa)\b",
     ["Kedengarannya hari ini cukup berat. Ada kejadian tertentu yang bikin kamu merasa begitu?", "Aku dengerin, kok. Bagian mana yang paling bikin kamu kepikiran? 🫂"]),
    (r"\b(senang|bahagia|happy|lucu|seru|berhasil|menang)\b",
     ["Wah, ikut senang dengernya! Apa bagian paling menyenangkan dari itu?", "YESSS! Ceritain dong, apa yang terjadi? 🎉"]),
    (r"\b(cinta|sayang|love|kangen|rindu|gebetan|crush)\b",
     ["Eaaa, sepertinya ada cerita hati nih. Lagi dekat sama seseorang?", "Wah, topik berbunga-bunga. Ada kejadian baru soal dia? 🌸"]),
    (r"\b(bosan|gabut|bingung mau ngapain)\b",
     ["Kita cari kegiatan, yuk. Kamu lagi di rumah atau sedang di luar?", "Mode gabut aktif. Mau ngobrol random, tebak-tebakan, atau bikin ide absurd? 🎲"]),
    (r"\b(makasih|terima kasih|thanks)\b",
     ["Sama-sama! Senang kalau obrolan ini membantu. 💖", "Hehe, dengan senang hati. Ada hal lain yang masih mau kamu bahas?"]),
    (r"\b(bye|dadah|sampai jumpa|good night|selamat tidur)\b",
     ["Dadah! Semoga sisa harimu menyenangkan. Jangan lupa istirahat, ya. 🌙", "Sampai nanti! Katsu standby di sini. 👋"]),
    (r"\b(siapa kamu|namamu|kamu siapa)\b",
     ["Aku Katsu, teman ngobrol mini yang tinggal di userbot ini. 🤖", "Namaku Katsu! Aku bisa nemenin ngobrol dan menanggapi cerita kamu. 😺"]),
    (r"\b(roti|masak|makanan|resep|masak)\b",
     ["Wah, ngomongin makanan! Kamu lagi masak sesuatu atau sedang cari ide resep?", "Menarik! Kamu lebih suka bikin makanan manis atau gurih? 🍞"]),
    (r"\b(kode|coding|program|website|aplikasi|error|bug)\b",
     ["Wah, anak teknologi nih. Lagi mengerjakan proyek apa sekarang?", "Ada yang sedang error atau kamu lagi merancang fitur baru? 💻"]),
    (r"\b(tiktok|konten|video|followers|fyp)\b",
     ["Lagi bahas dunia konten! Kamu sedang cari ide, bikin video, atau mengembangkan akun?", "Konten seperti apa yang ingin kamu buat? Yang lucu, informatif, atau plot twist? 🎬"]),
)

FOLLOW_UPS = {
    "why": r"^(kenapa|kok bisa|mengapa|alasannya apa)\??$",
    "continue": r"^(terus|lalu|habis itu|lanjut|trus)\??$",
    "agree": r"^(iya|ya|betul|benar|bener|setuju|wkwk|haha|hehe)\W*$",
    "clarify": r"^(maksudnya|gimana|bagaimana|contohnya|yang mana)\??$",
    "ask": r"^(terus gimana|jadi gimana|menurutmu|terus apa)\??$",
}

HELP_TEXT = (
    "Topik yang bisa kamu coba:\n"
    "• .chat halo\n"
    "• .chat hari ini capek banget\n"
    "• .chat aku lagi gabut\n"
    "• .chat aku sedang bikin website\n"
    "• .chat reset — hapus konteks obrolanmu\n\n"
    "Katsu akan mencoba mengaitkan balasan dengan pesanmu sebelumnya."
)

# Konteks disimpan per akun userbot, chat, dan pengirim agar percakapan grup
# dari beberapa pengguna tidak tercampur. Penyimpanan ini bersifat sementara.
_CONVERSATIONS = {}


def _topic_reply(prompt, history):
    normalized = prompt.lower().strip()
    for pattern, replies in RESPONSES:
        if re.search(pattern, normalized):
            return random.choice(replies), prompt

    previous = history.get("last_prompt", "")
    if previous and len(normalized) < 55:
        if re.match(FOLLOW_UPS["why"], normalized):
            return f"Soal yang tadi kamu ceritakan — bagian mana yang menurutmu paling perlu kita pahami dulu?", previous
        if re.match(FOLLOW_UPS["continue"], normalized):
            return f"Oke, kita lanjut dari ceritamu tentang “{previous[:100]}”. Apa yang terjadi setelah itu?", previous
        if re.match(FOLLOW_UPS["agree"], normalized):
            return f"Hehe, aku nangkep. Dari cerita “{previous[:100]}” tadi, ada detail lain yang belum kamu ceritakan?", previous
        if re.match(FOLLOW_UPS["clarify"], normalized) or re.match(FOLLOW_UPS["ask"], normalized):
            return f"Maksudku, tentang “{previous[:100]}” tadi: bagian mana yang ingin kamu bahas lebih dalam?", previous

    if previous:
        return f"Ngomong-ngomong, tadi kamu sempat cerita “{previous[:100]}”. Itu masih jadi hal yang ingin kamu bahas, atau sekarang ada topik baru?", prompt
    return random.choice((
        f"Menarik, kamu bilang “{prompt[:100]}”. Bisa ceritakan sedikit lebih detail supaya aku nggak salah menangkap maksudmu?",
        f"Aku mau memahami ceritamu soal “{prompt[:100]}”. Hal apa yang paling penting dari situ buat kamu?",
        f"Oke, aku ikuti. Apa yang membuat kamu kepikiran tentang “{prompt[:100]}”?",
    )), prompt


async def _send_or_edit(message, text):
    if getattr(message, "outgoing", False):
        return await message.edit_text(text)
    return await message.reply_text(text)


@PY.UBOT("chat")
async def katsu_chat(client, message):
    prompt = " ".join(message.command[1:]).strip() if message.command else ""
    sender = message.from_user
    sender_id = sender.id if sender else client.me.id
    key = (client.me.id, message.chat.id, sender_id)
    history = _CONVERSATIONS.setdefault(key, {})

    if prompt.lower() in ("help", "bantuan", "menu"):
        return await _send_or_edit(message, HELP_TEXT)
    if prompt.lower() in ("reset", "clear", "hapus"):
        _CONVERSATIONS.pop(key, None)
        return await _send_or_edit(message, "Konteks obrolanmu sudah direset. ✨ Kita mulai dari awal, ya!")

    if not prompt:
        answer = random.choice(GREETINGS)
    else:
        prompt = prompt[:500]
        answer, topic = _topic_reply(prompt, history)
        history["last_prompt"] = topic
        history["last_answer"] = answer

    animated = await _send_or_edit(message, "Katsu: (｡•̀ᴗ-)✧\nlagi membaca pesanmu...")
    await asyncio.sleep(0.45)
    await animated.edit_text("Katsu: (•̀ᴗ•́)و\nmenyusun balasan... ▰▰▱")
    await asyncio.sleep(0.45)
    await animated.edit_text("Katsu: (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧\n" + answer)
