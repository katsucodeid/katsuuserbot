import asyncio
import random
import re

from Pyrogram import *  # noqa: F401
from pyrogram.enums import ChatType

from PyroUbot import PY


__MODULE__ = "chat animasi"
__HELP__ = """
<b>💬 Chat Animasi Katsu</b>

<blockquote>
• <code>{0}chat</code> — sapa Katsu dan mulai obrolan.
• <code>{0}chat [pesan]</code> — ajak Katsu ngobrol.
• <code>{0}chat help</code> — lihat contoh topik.
</blockquote>

Katsu membalas dengan animasi mengetik, ekspresi karakter, dan respons santai.
Kirim perintah lagi untuk melanjutkan percakapan.
"""

GREETINGS = (
    "WOOO! Ada yang datang! Aku Katsu, teman ngobrol versi mini. 🐾",
    "Halooo! *muncul dari balik layar* Ada cerita apa hari ini? ✨",
    "Yoo! Sinyal obrolan terdeteksi. Katsu siap nemenin kamu. 🤖",
)

RESPONSES = (
    (r"\b(hai|halo|hello|hi|pagi|siang|sore|malam)\b",
     ["Halooo juga! Gimana hari kamu? 🌷", "YOOO! Akhirnya kamu muncul juga. ✨"]),
    (r"\b(apa kabar|kabarmu|how are you)\b",
     ["Aku baik! Barusan ngecas energi pakai 100% keimutan. 🔋", "Baik dong. Kamu sendiri gimana? 🐣"]),
    (r"\b(sedih|capek|lelah|bad mood|kesepian|stres)\b",
     ["Sini duduk dulu. Kamu nggak harus pura-pura kuat terus, ya. 🫂", "Aduh, hari ini berat ya? Tarik napas pelan. Aku temenin sebentar. 🌧️"]),
    (r"\b(senang|bahagia|happy|lucu|seru|berhasil)\b",
     ["WAHHH ikut senang dengernya!! 🎉 Ceritain bagian paling serunya!", "Energi positif terdeteksi!! *confetti mode ON* 🎊"]),
    (r"\b(cinta|sayang|love|kangen|rindu)\b",
     ["Eaaa, siapa nih yang lagi berbunga-bunga? 🌸", "Katsu mengirim satu paket peluk virtual. (づ｡◕‿‿◕｡)づ"]),
    (r"\b(bosan|gabut|bingung mau ngapain)\b",
     ["Mode gabut aktif. Mau tebak-tebakan, cerita absurd, atau ngobrol random? 🎲", "Kita bikin hari ini sedikit lebih menarik, yuk. Aku punya banyak ekspresi konyol. 😼"]),
    (r"\b(makasih|terima kasih|thanks)\b",
     ["Sama-samaaa! Senang bisa bantu. 💖", "Hehe, dengan senang hati! Jangan sungkan mampir lagi. 🐾"]),
    (r"\b(bye|dadah|sampai jumpa|good night|selamat tidur)\b",
     ["Dadah! Jangan lupa istirahat dan jaga diri, ya. 🌙", "Katsu melambaikan tangan sampai kamu nggak kelihatan lagi. 👋"]),
    (r"\b(siapa kamu|namamu|kamu siapa)\b",
     ["Aku Katsu! Maskot chat kecil yang tinggal di userbot ini. 🤖", "Namaku Katsu. Spesialis menyambut pesan dan membagikan ekspresi aneh. 😺"]),
    (r"\b(terima|pacar|jadian|nikah)\b",
     ["Waduh, obrolannya naik level nih. Aku masih berupa baris kode, hehe. 💻", "Katsu tersipu sampai kipas server berputar kencang. 🌸"]),
)

FALLBACKS = [
    "Hmm, menarik juga. Ceritain lebih lanjut dong. 👀",
    "Otak pixel-ku sedang memproses... tapi aku masih menyimak! 🧠",
    "Wkwk, aku menangkap maksudmu. Terus, setelah itu gimana?",
    "Kalau pesanmu punya soundtrack, kira-kira lagunya apa? 🎧",
    "Aku belum punya jawaban paling jago untuk itu, tapi aku mau dengar ceritamu. 🐣",
    "Plot twist? Atau ini baru awal ceritanya? 🍿",
]

HELP_TEXT = (
    "Topik yang bisa kamu coba:\n"
    "• Sapa Katsu: .chat halo\n"
    "• Cerita suasana hati: .chat hari ini capek banget\n"
    "• Ngobrol random: .chat aku lagi gabut\n"
    "• Tanya tentang Katsu: .chat kamu siapa?\n\n"
    "Kirim perintah .chat lagi untuk melanjutkan."
)


def make_reply(text):
    normalized = text.lower()
    for pattern, replies in RESPONSES:
        if re.search(pattern, normalized):
            return random.choice(replies)
    return random.choice(FALLBACKS)


async def _send_or_edit(message, text):
    if getattr(message, "outgoing", False):
        return await message.edit_text(text)
    return await message.reply_text(text)


@PY.UBOT("chat")
async def katsu_chat(client, message):
    prompt = " ".join(message.command[1:]).strip() if message.command else ""

    if prompt.lower() in ("help", "bantuan", "menu"):
        return await _send_or_edit(message, HELP_TEXT)

    if not prompt:
        answer = random.choice(GREETINGS)
    else:
        prompt = prompt[:500]
        answer = make_reply(prompt)

    animated = await _send_or_edit(message, "Katsu: (｡•̀ᴗ-)✧\nlagi membaca pesanmu...")
    await asyncio.sleep(0.55)
    await animated.edit_text("Katsu: (•̀ᴗ•́)و\nmenyusun balasan... ▰▱▱")
    await asyncio.sleep(0.55)
    await animated.edit_text("Katsu: (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧\n" + answer)
