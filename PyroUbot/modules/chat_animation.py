import ast
import asyncio
import operator
import random
import re
from html import escape

from PyroUbot import PY


__MODULE__ = "chat animasi"
__HELP__ = """
<b>💬 Katsu Chat</b>
<blockquote>
• <code>{0}chat [pesan]</code> — ngobrol santai dengan Katsu.
• <code>{0}chat help</code> — panduan.
• <code>{0}chat reset</code> — mulai percakapan dari awal.
</blockquote>
Katsu menjawab pertanyaan sederhana, memahami konteks lanjutan, dan tidak memaksa semua pesan menjadi satu topik.
"""

GREETINGS = (
    "YOOO! 😺 Ada apa nih? Mau ngobrol santai, nanya sesuatu, atau bahas hal random?",
    "Halooo! Katsu hadir. Cerita aja, mau yang serius sampai yang absurd juga boleh ✨",
    "Wih, kamu datang! Lagi kepikiran sesuatu atau cuma pengin ngobrol?",
)

NUMBER_WORDS = {
    "nol": 0, "kosong": 0, "satu": 1, "se": 1, "dua": 2, "tiga": 3,
    "empat": 4, "lima": 5, "enam": 6, "tujuh": 7, "delapan": 8,
    "sembilan": 9, "sepuluh": 10, "sebelas": 11, "seratus": 100,
    "seribu": 1000,
}
OPS = {
    "tambah": "+", "ditambah": "+", "plus": "+", "jumlah": "+",
    "kurang": "-", "dikurangi": "-", "minus": "-",
    "kali": "*", "dikali": "*", "perkalian": "*", "x": "*",
    "bagi": "/", "dibagi": "/", "per": "/", "modulo": "%",
    "mod": "%", "pangkat": "**", "kuadrat": "**",
}
SAFE_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}


# Konteks singkat per userbot, chat, dan pengirim.
_CONVERSATIONS = {}


def _safe(value, limit=180):
    return escape(str(value or "")[:limit], quote=False)


def _normalize(value):
    value = (value or "").strip().lower()
    value = re.sub(r"https?://\S+", "tautan", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" \t\r\n")


def _eval_math(node):
    if isinstance(node, ast.Expression):
        return _eval_math(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _eval_math(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    if isinstance(node, ast.BinOp) and type(node.op) in SAFE_BINOPS:
        left, right = _eval_math(node.left), _eval_math(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("Pangkat terlalu besar")
        result = SAFE_BINOPS[type(node.op)](left, right)
        if abs(result) > 10**15:
            raise ValueError("Hasil terlalu besar")
        return result
    raise ValueError("Ekspresi tidak didukung")


def _math_answer(prompt):
    text = _normalize(prompt)
    text = re.sub(r"\b(berapa|hasilnya|hasil|adalah|sama dengan|hitung|berapa hasil|tolong hitung)\b", " ", text)
    tokens = re.findall(r"\d+(?:[.,]\d+)?|[a-z]+|[()+*/%\-]", text)
    if not tokens:
        return None

    converted = []
    recognized = 0
    for token in tokens:
        if token in NUMBER_WORDS:
            converted.append(str(NUMBER_WORDS[token]))
            recognized += 1
        elif token in OPS:
            converted.append(OPS[token])
            recognized += 1
        elif re.fullmatch(r"\d+(?:[.,]\d+)?", token) or token in ("(", ")"):
            converted.append(token.replace(",", "."))
            recognized += 1
        else:
            return None

    expression = " ".join(converted)
    if recognized < 3 or not re.search(r"[+*/%\-]", expression):
        return None
    try:
        result = _eval_math(ast.parse(expression, mode="eval"))
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        shown = f"{result:,}".replace(",", ".") if isinstance(result, int) else str(round(result, 8))
        return f"Gampang 😎 {expression} = **{shown}**"
    except ZeroDivisionError:
        return "Waduh, pembagian dengan nol nggak bisa dilakukan 😅"
    except Exception:
        return None


INTENTS = (
    (r"\b(siapa kamu|kamu siapa|nama kamu|namamu|kenalan dong)\b",
     ("Aku Katsu! Teman ngobrol virtual yang siap nemenin kamu. Mau bahas apa? 🤖",)),
    (r"\b(apa kabar|gimana kabar|kabarmu)\b",
     ("Aku aman, siap diajak ngobrol kapan aja 😄 Kamu sendiri gimana hari ini?",)),
    (r"\b(terima kasih|makasih|thanks|thank you|thx)\b",
     ("Sama-sama! Kalau ada yang mau dibahas lagi, gas aja ✨", "Siap, senang bisa bantu! 😺")),
    (r"\b(selamat tidur|good night|mau tidur|aku tidur dulu|bobok)\b",
     ("Oke, istirahat yang nyenyak! Jangan lupa recharge energi. 🌙",)),
    (r"\b(bye|dadah|sampai jumpa|aku pergi dulu)\b",
     ("Dadah! Mampir lagi kapan-kapan, ya 👋",)),
    (r"\b(cemas|khawatir|overthinking|takut|panik|gelisah)\b",
     ("Aduh, pasti melelahkan kalau pikiran muter terus. Mau cerita apa yang bikin kamu kepikiran? Kita urai pelan-pelan.",)),
    (r"\b(sedih|nangis|kecewa|patah hati|kesepian)\b",
     ("Aku dengerin. Nggak perlu pura-pura baik-baik aja di sini. Apa yang terjadi?",)),
    (r"\b(senang|bahagia|berhasil|menang|lulus|diterima)\b",
     ("WAAH, ikut senang! 🎉 Cerita dong, apa kabar baiknya?",)),
    (r"\b(bosan|gabut|bete)\b",
     ("Wkwk, mode gabut aktif 😂 Mau main tebak-tebakan, bahas teori random, bikin ide absurd, atau ngobrol bebas?",)),
    (r"\b(coding|program|website|aplikasi|apk|error|bug|github|server|python|javascript)\b",
     ("Wih, bahas teknologi! 💻 Lagi bikin apa atau ada error yang mau kita bedah? Kirim detailnya, kita cari solusi bareng.",)),
    (r"\b(tiktok|konten|video|followers|fyp|caption)\b",
     ("Oke, dunia konten! 🎬 Lagi cari ide, naskah, caption, atau strategi biar kontennya lebih menarik?",)),
    (r"\b(game|gaming|minecraft|mobile legends|roblox|genshin|valorant)\b",
     ("Gamer mode on 🎮 Lagi main apa? Mau bahas strategi, rekomendasi, atau ide bikin game?",)),
    (r"\b(musik|lagu|nyanyi|konser|playlist)\b",
     ("Bahas musik, gas! 🎧 Akhir-akhir ini lagu apa yang paling sering kamu putar?",)),
    (r"\b(film|anime|manga|drakor|series|komik)\b",
     ("Wah, bahas tontonan! Kamu lagi ngikutin judul apa? Jangan-jangan ada plot twist yang bikin emosi 😂",)),
)


def _reply(prompt, history):
    text = _normalize(prompt)
    if not text:
        return random.choice(GREETINGS)

    # Pertanyaan hitungan harus dijawab sebelum aturan topik umum.
    math_result = _math_answer(text)
    if math_result:
        return math_result

    # Sapaan, perpindahan topik, dan pertanyaan sederhana ditangani langsung.
    if re.fullmatch(r"(halo|hai|hello|hi|p|pagi|siang|sore|malam|assalamualaikum)[!. ]*", text):
        return random.choice(GREETINGS)

    if re.search(r"\b(sedang pindah topik|lagi pindah topik|ganti topik|bahas yang lain|topik lain|skip dulu)\b", text):
        history.clear()
        return "Wkwk siap, kita reset arah obrolannya 😄 Mau bahas apa sekarang? Bebas, nggak harus nyambung sama yang tadi."

    if re.fullmatch(r"(iya|ya|yap|betul|bener|wkwk+|haha+|hehe+|hmm+)[!. ]*", text):
        if history.get("last_question"):
            return "Nah, lanjut 😄 Ceritain aja, aku ngikutin."
        return "Hehe 😄 Oke, terus ada yang mau kamu ceritain?"

    if re.fullmatch(r"(terus|lanjut|habis itu|trus)[?!. ]*", text):
        return "Terus gimana? Aku nyimak nih 👀"

    if re.fullmatch(r"(kenapa|kok|kok bisa|mengapa)[?!. ]*", text):
        return "Bagian yang mana nih? Kasih sedikit konteks biar aku nggak asal nebak 😄"

    if re.fullmatch(r"(gatau|gak tahu|nggak tahu|bingung|entahlah)[!. ]*", text):
        return "Santai, nggak harus langsung tahu jawabannya. Mau kita cari tahu bareng, atau pindah ke obrolan yang lebih ringan?"

    for pattern, replies in INTENTS:
        if re.search(pattern, text):
            return random.choice(replies)

    if re.search(r"\b(dia|mereka|orang itu|hal tadi|yang tadi|masalah itu|kejadian itu)\b", text) and history.get("last_topic"):
        return "Ooh, ini masih soal yang tadi, ya? Ceritain bagian yang baru—aku coba ikuti tanpa buru-buru menyimpulkan."

    if text.endswith("?"):
        return "Hmm, pertanyaan bagus. Aku belum punya cukup informasi untuk memastikan jawabannya. Bisa kasih sedikit konteks atau detail yang kamu maksud?"

    if re.match(r"^(aku|saya|gue|gw)\s+(lagi|sedang|pengen|ingin|mau)\b", text):
        return "Ohh, lagi ada rencana atau kegiatan nih. Cerita dong, lagi ngapain? 😄"

    if len(text.split()) <= 3:
        return random.choice((
            "Wkwk, terus? Ceritain lebih banyak dong 😄",
            "Oke, aku nangkep. Ada cerita di balik itu?",
            "Menarik 👀 Mau bahas lebih jauh atau ada hal lain?",
        ))

    return random.choice((
        "Oke, aku nangkep maksud umumnya. Bagian mana yang paling pengin kamu bahas dulu?",
        "Hmm, menarik juga. Menurutmu bagian paling penting dari itu apa?",
        "Lanjut, aku nyimak. Jangan sungkan cerita dengan gaya bahasamu sendiri 😄",
    ))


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
    command = _normalize(prompt)

    if command in ("help", "bantuan", "menu"):
        return await _send_or_edit(message, __HELP__)
    if command in ("reset", "clear", "hapus", "mulai ulang"):
        _CONVERSATIONS.pop(key, None)
        return await _send_or_edit(message, "Sip, obrolan kita mulai dari nol lagi. ✨")

    if key not in _CONVERSATIONS and len(_CONVERSATIONS) >= 1000:
        _CONVERSATIONS.pop(next(iter(_CONVERSATIONS)))
    history = _CONVERSATIONS.setdefault(key, {})
    prompt = prompt[:500]
    answer = _reply(prompt, history)
    if prompt:
        history["last_prompt"] = prompt
        history["last_question"] = prompt.endswith("?")
        history["last_topic"] = " ".join(prompt.lower().split()[:5])

    animated = await _send_or_edit(message, "Katsu: (｡•̀ᴗ-)✧\nlagi mikir bentar...")
    await asyncio.sleep(0.25)
    await animated.edit_text("Katsu: (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧\n" + answer)
