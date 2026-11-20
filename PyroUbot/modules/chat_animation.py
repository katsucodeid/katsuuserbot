import asyncio
import random
import re
import unicodedata
from html import escape

from PyroUbot import PY


__MODULE__ = "chat animasi"
__HELP__ = """
<b>💬 Chat Animasi Katsu</b>
<blockquote>
• <code>{0}chat</code> — mulai atau lanjutkan obrolan.
• <code>{0}chat [pesan]</code> — ngobrol dengan Katsu.
• <code>{0}chat help</code> — lihat panduan.
• <code>{0}chat reset</code> — hapus konteks percakapan.
</blockquote>
Katsu mengenali lebih banyak topik, ungkapan sehari-hari, emosi, dan pertanyaan lanjutan.
Konteks dipisahkan untuk setiap pengguna dan chat.
"""

GREETINGS = (
    "WOOO, akhirnya kamu muncul! 🐾 Lagi ada cerita apa?",
    "Halooo! *melambaikan tangan dari balik layar* Mau ngobrol soal apa hari ini? ✨",
    "Yoo, Katsu online! Mau cerita serius, bercanda, atau bahas hal random juga boleh.",
    "Eh, hai! Aku siap menyimak. Hari ini berjalan baik atau malah penuh plot twist?",
)

# Pola spesifik diperiksa lebih dahulu agar maksud percakapan tidak tertukar.
INTENTS = (
    (r"\b(siapa kamu|kamu siapa|nama kamu|namamu|kenalan dong)\b", (
        "Aku Katsu! Teman ngobrol kecil di userbot ini. Aku mencoba memahami konteks obrolan, bukan cuma membalas satu kata. 🤖",
        "Namaku Katsu. Anggap saja aku teman ngobrol yang suka penasaran dan siap mendengarkan ceritamu. 😺",
    )),
    (r"\b(apa kabar|gimana kabar|kabarmu|how are you)\b", (
        "Aku baik dan siap diajak ngobrol! Tapi sekarang giliranmu: kabarmu sungguhan gimana, bukan jawaban formal 'baik' doang? 😄",
        "Sistem Katsu aman terkendali. Kalau kamu sendiri, belakangan ini lebih sering merasa tenang atau justru banyak pikiran?",
    )),
    (r"\b(maaf|sorry|minta maaf|aku salah)\b", (
        "Nggak apa-apa, kita pelan-pelan saja. Kamu mau cerita apa yang sebenarnya terjadi?",
        "Aku dengar. Mengakui sesuatu memang kadang nggak mudah. Apa bagian yang paling ingin kamu perbaiki?",
    )),
    (r"\b(terima kasih|makasih|thanks|thank you|thx)\b", (
        "Sama-sama! Senang kalau obrolan kita ada gunanya. Masih ada yang mengganjal atau sudah sedikit lega?",
        "Hehe, dengan senang hati! Aku masih di sini kalau kamu mau lanjut cerita. 💛",
    )),
    (r"\b(selamat tidur|good night|bobok|mau tidur|aku tidur dulu)\b", (
        "Istirahat yang cukup, ya. Semoga besok bangun dengan kepala lebih ringan. Sampai ketemu lagi! 🌙",
        "Oke, waktunya isi ulang energi. Jangan bawa semua beban hari ini sampai ke mimpi, ya. 😴",
    )),
    (r"\b(bye|dadah|sampai jumpa|sampai nanti|aku pergi dulu)\b", (
        "Dadah! Jaga diri baik-baik. Kapan pun mau ngobrol lagi, panggil Katsu. 👋",
        "Sampai nanti! Semoga ada hal baik yang menunggumu setelah ini. ✨",
    )),
    (r"\b(pacar|gebetan|crush|pdkt|putus|mantan|cinta|sayang|rindu|kangen|selingkuh)\b", (
        "Wah, sepertinya ada cerita hati. Ini soal seseorang yang sedang kamu dekati, hubungan yang sudah berjalan, atau justru seseorang dari masa lalu?",
        "Urusan perasaan memang kadang rumit. Kamu lebih butuh didengarkan dulu, atau ingin kita pikirkan langkah yang bisa kamu ambil?",
        "Aku nggak mau buru-buru menyimpulkan. Apa kejadian yang paling membuatmu kepikiran soal dia?",
    )),
    (r"\b(cemas|khawatir|overthinking|kepikiran terus|takut|panik|gelisah)\b", (
        "Pikiran yang berputar terus itu melelahkan. Coba kita urai satu-satu: apa hal paling spesifik yang kamu takutkan akan terjadi?",
        "Aku dengar kamu lagi banyak pikiran. Mana yang benar-benar sudah terjadi, dan mana yang masih berupa kemungkinan di kepalamu?",
    )),
    (r"\b(sedih|nangis|kecewa|hancur|terpuruk|patah hati|sendirian|kesepian)\b", (
        "Kedengarannya ini nggak ringan buatmu. Aku nggak akan menyuruhmu langsung berpikir positif. Mau cerita apa yang membuat perasaanmu sampai seperti ini?",
        "Aku di sini buat menyimak. Dari semua yang terjadi, bagian mana yang paling menyakitkan atau paling sulit kamu terima?",
        "Nggak harus merapikan ceritanya dulu. Ceritakan saja dengan bahasamu sendiri, aku akan coba mengikuti.",
    )),
    (r"\b(capek|cape|lelah|burnout|jenuh|kelelahan|mumet|pusing)\b", (
        "Sepertinya energimu sudah terkuras. Ini lebih karena aktivitas yang menumpuk, orang-orang di sekitarmu, atau pikiran yang nggak berhenti?",
        "Kalau memungkinkan, ambil jeda sebentar. Kamu merasa capek secara fisik, mental, atau dua-duanya?",
    )),
    (r"\b(senang|bahagia|happy|excited|berhasil|menang|lulus|diterima|akhirnya bisa)\b", (
        "WAAH, ikut senang dengarnya! 🎉 Apa yang terjadi? Ceritakan bagian yang paling bikin kamu bangga!",
        "Nah, kabar seperti ini yang menyenangkan! Kamu sudah lama mengusahakan hal itu atau justru datang sebagai kejutan?",
    )),
    (r"\b(bosan|gabut|bete|nggak ada kerjaan|tidak ada kegiatan)\b", (
        "Mode gabut terdeteksi. 😂 Mau cari aktivitas, main pertanyaan random, bikin ide kreatif, atau ngobrol ngalor-ngidul?",
        "Kadang bosan itu tanda butuh suasana baru. Kamu lagi punya waktu luang sebentar atau benar-benar nggak ada agenda?",
    )),
    (r"\b(sekolah|kuliah|kampus|ujian|skripsi|tugas|dosen|guru|belajar|nilai)\b", (
        "Oke, dunia pendidikan. Kamu lagi menghadapi tugas, ujian, materi yang susah dipahami, atau ada cerita tentang lingkungan sekolah/kampus?",
        "Bagian mana yang paling menantang sekarang? Kita bisa pecah jadi langkah kecil supaya nggak terasa menumpuk.",
    )),
    (r"\b(kerja|pekerjaan|kantor|bos|rekan kerja|karier|interview|wawancara|gaji|resign)\b", (
        "Wah, soal pekerjaan. Ini lebih ke beban kerja, hubungan dengan orang kantor, mencari peluang baru, atau arah karier?",
        "Aku penasaran konteksnya. Kamu sedang mencari pekerjaan, menjalani pekerjaan sekarang, atau mempertimbangkan perubahan?",
    )),
    (r"\b(uang|duit|keuangan|hemat|tabungan|utang|boros|penghasilan|bisnis|jualan|usaha)\b", (
        "Kita bahas soal keuangan, yuk. Kamu ingin mengatur pengeluaran, menabung, mencari pemasukan, atau sedang menghadapi masalah tertentu?",
        "Biar nggak asal memberi saran, ceritakan dulu tujuan dan situasinya. Apa yang paling ingin kamu benahi?",
    )),
    (r"\b(keluarga|orang tua|ortu|ayah|ibu|adik|kakak|saudara|rumah)\b", (
        "Cerita keluarga kadang punya banyak lapisan. Ada kejadian tertentu di rumah, atau ini sesuatu yang sudah lama kamu pendam?",
        "Aku simak. Kamu ingin mencari cara menghadapi situasi itu, atau untuk sekarang hanya ingin mengeluarkan isi pikiran?",
    )),
    (r"\b(roti|masak|memasak|makanan|resep|kue|adonan|oven|mixer|kuliner)\b", (
        "Wah, dapur memanggil! 🍞 Kamu sedang praktik resep, mencari inspirasi menu, atau ada bagian proses memasak yang bikin penasaran?",
        "Tim manis atau gurih nih? Ceritakan bahan atau makanan yang sedang kamu kerjakan, kita bahas detailnya.",
    )),
    (r"\b(kode|coding|program|programming|website|web|aplikasi|apk|error|bug|github|server|database|python|javascript)\b", (
        "Mode teknologi aktif. 💻 Kamu sedang membangun sesuatu, memperbaiki error, atau mencari ide fitur? Kalau ada pesan error, kirim teksnya supaya bisa kita telusuri.",
        "Menarik! Ceritakan target akhirnya dan bagian yang sekarang menghambat. Kita bedah dari gejala, penyebab, lalu solusi.",
        "Wah, proyek apa kali ini? Aku ingin tahu teknologi yang dipakai dan hasil seperti apa yang kamu harapkan.",
    )),
    (r"\b(tiktok|konten|video|followers|follower|fyp|creator|edit video|viral|caption)\b", (
        "Dunia konten! 🎬 Kamu sedang mencari konsep, menyusun naskah, mengejar konsistensi, atau ingin memahami kenapa sebuah video performanya begitu?",
        "Kita cari sudut yang nggak pasaran. Target penontonnya siapa dan kesan apa yang ingin mereka ingat setelah menonton?",
    )),
    (r"\b(game|gaming|gamer|minecraft|mobile legends|mlbb|roblox|genshin|valorant|main game)\b", (
        "Gamer detected! 🎮 Kamu lagi main apa? Mau ngobrol soal gameplay, rekomendasi, strategi, atau ide bikin game sendiri?",
        "Kalau disuruh memilih, kamu lebih suka game yang kompetitif, eksplorasi dunia, cerita kuat, atau santai buat mengisi waktu?",
    )),
    (r"\b(musik|lagu|nyanyi|konser|band|album|playlist)\b", (
        "Asyik, bahas musik! 🎧 Akhir-akhir ini ada lagu yang kamu putar berulang-ulang? Kenapa lagu itu terasa cocok dengan suasana hatimu?",
        "Selera musikmu cenderung ke genre apa? Aku penasaran lagu yang belakangan paling mewakili mood-mu.",
    )),
    (r"\b(film|anime|manga|series|drakor|drama|komik|karakter)\b", (
        "Wah, waktunya bahas cerita! Kamu sedang mengikuti judul tertentu atau ingin rekomendasi berdasarkan genre dan suasana?",
        "Kamu lebih suka cerita dengan plot twist, perkembangan karakter yang kuat, komedi, atau dunia fantasi yang detail?",
    )),
    (r"\b(hujan|cuaca|panas|dingin|mendung)\b", (
        "Cuaca memang bisa mengubah suasana. Di tempatmu sekarang lagi seperti apa? Cocok buat rebahan atau malah bikin aktivitas terganggu? 🌦️",
        "Kalau cuacanya begini, kamu tim menikmati suasana dari rumah atau tetap ingin keluar?",
    )),
    (r"\b(halo|hai|hello|hi|pagi|siang|sore|malam|assalamualaikum|salam)\b", (
        "Halooo juga! Gimana kabarmu? Ada cerita baru atau mau mulai obrolan random? 😄",
        "YOOO! Senang kamu mampir. Hari ini ada kejadian menarik?",
    )),
)

FOLLOW_UPS = {
    "why": r"^(kenapa|kok bisa|mengapa|alasannya|alasannya apa|kok begitu)\??$",
    "continue": r"^(terus|lalu|habis itu|setelah itu|lanjut|trus)\??$",
    "agree": r"^(iya|ya|yap|betul|benar|bener|setuju|wkwk+|haha+|hehe+|ohh+|hmm+)[.! ]*$",
    "clarify": r"^(maksudnya|gimana|bagaimana|contohnya|yang mana|misalnya|hah|maksudmu apa)\??$",
    "advice": r"^(terus gimana|jadi gimana|aku harus apa|solusinya|ada saran|menurutmu gimana)\??$",
    "repeat": r"^(apa|apaan|yang tadi|ulang|ulang dong|bisa jelaskan lagi)\??$",
    "dont_know": r"^(gatau|nggak tahu|gak tahu|tidak tahu|entahlah|bingung|aku bingung)[.! ]*$",
    "new_topic": r"^(ganti topik|topik lain|bahas yang lain|lupakan yang tadi|skip dulu)[.! ]*$",
    "no": r"^(nggak|enggak|gak|tidak|bukan|belum|kurang tepat)[.! ]*$",
}

HELP_TEXT = (
    "<b>Contoh obrolan:</b>\n"
    "• <code>.chat akhir-akhir ini aku gampang cemas</code>\n"
    "• <code>.chat aku sedang membuat website</code>\n"
    "• <code>.chat akhirnya aku lulus!</code>\n"
    "• <code>.chat aku bingung soal pekerjaan</code>\n"
    "• <code>.chat terus?</code> — lanjutkan konteks\n"
    "• <code>.chat kenapa?</code> — tanyakan alasan\n"
    "• <code>.chat reset</code> — hapus konteks\n\n"
    "Katsu mengenali beragam topik dan ungkapan. Ia tetap memiliki keterbatasan dan bukan AI berbasis model bahasa."
)

# Konteks sementara dipisahkan per akun userbot, chat, dan pengirim.
# Konteks hilang ketika proses userbot dimulai ulang.
_CONVERSATIONS = {}


def _safe(value, limit=160):
    return escape(str(value or "")[:limit], quote=False)


def _normalize(text):
    text = unicodedata.normalize("NFKC", text or "").lower().strip()
    text = re.sub(r"https?://\S+", " tautan ", text)
    text = re.sub(r"([a-z])\1{3,}", r"\1\1", text)
    text = re.sub(r"[^\w\s?!.,'-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _remember(history, prompt, answer, topic=None):
    history["last_prompt"] = prompt[:240]
    history["last_answer"] = answer[:500]
    history["topic"] = topic or history.get("topic", "obrolan")
    history["turns"] = history.get("turns", 0) + 1
    history["recent"] = (history.get("recent", []) + [prompt[:160]])[-4:]


def _follow_up_reply(text, history):
    previous = history.get("last_prompt", "")
    previous_answer = history.get("last_answer", "")
    if not previous:
        return None

    if re.match(FOLLOW_UPS["why"], text):
        return (
            f"Pertanyaanmu merujuk ke cerita tadi: “{_safe(previous, 110)}”. "
            "Aku belum mau menebak alasannya. Ada detail kejadian yang bisa membantu kita memahaminya?"
        )
    if re.match(FOLLOW_UPS["continue"], text):
        return f"Oke, kita lanjut dari “{_safe(previous, 110)}”. Apa yang terjadi setelah itu? Ceritakan bagian berikutnya, aku ikuti."
    if re.match(FOLLOW_UPS["agree"], text):
        return f"Hehe, berarti kita nyambung. Soal “{_safe(previous, 90)}” tadi, ada detail lain yang belum sempat kamu ceritakan?"
    if re.match(FOLLOW_UPS["clarify"], text):
        return f"Maksudku, kita sedang membahas “{_safe(previous, 100)}”. Bagian mana yang terasa belum jelas? Aku coba jelaskan dengan cara berbeda."
    if re.match(FOLLOW_UPS["advice"], text):
        return f"Kalau berangkat dari ceritamu tentang “{_safe(previous, 100)}”, langkah pertama adalah memastikan apa yang paling ingin kamu ubah. Kamu ingin hasil seperti apa dari situasi ini?"
    if re.match(FOLLOW_UPS["repeat"], text):
        return f"Tadi kamu bilang: “{_safe(previous, 180)}”. Aku menanggapinya begini: {_safe(previous_answer, 220)}"
    if re.match(FOLLOW_UPS["dont_know"], text):
        return f"Nggak apa-apa kalau belum tahu jawabannya. Kita mulai dari cerita sebelumnya: “{_safe(previous, 100)}”. Bagian mana yang paling bikin kamu ragu?"
    if re.match(FOLLOW_UPS["new_topic"], text):
        return "Siap, kita ganti topik. Mau mulai dari hal ringan, cerita keseharian, teknologi, hiburan, atau sesuatu yang lagi kamu pikirkan?"
    if re.match(FOLLOW_UPS["no"], text):
        return f"Oke, berarti tanggapanku tadi belum tepat. Terima kasih sudah mengoreksi. Apa yang sebenarnya kamu maksud soal “{_safe(previous, 100)}”?"
    return None


def _topic_reply(prompt, history):
    text = _normalize(prompt)
    if not text:
        return random.choice(GREETINGS), "sapaan"

    follow_up = _follow_up_reply(text, history)
    if follow_up:
        return follow_up, history.get("topic", "obrolan")

    previous = history.get("last_prompt", "")
    if previous and re.match(r"^(soalnya|karena|tapi|padahal|akhirnya|ternyata|kemudian|jujur|sebenarnya|masalahnya|habis itu)\b", text):
        return (
            f"Oh, jadi ini masih nyambung dengan cerita tadi tentang “{_safe(previous, 90)}”. "
            f"Aku menangkap tambahan ceritamu: “{_safe(prompt, 110)}”. "
            "Lanjutkan saja, aku akan mengikuti urutannya supaya nggak salah paham."
        ), history.get("topic", "obrolan")

    for pattern, replies in INTENTS:
        if re.search(pattern, text):
            return random.choice(replies), "topik"

    if previous and re.search(r"\b(dia|mereka|orang itu|hal itu|masalah itu|kejadian itu|yang tadi|sebelumnya|maksudku)\b", text):
        return (
            f"Kalau yang kamu maksud adalah cerita sebelumnya tentang “{_safe(previous, 100)}”, "
            f"aku mengikuti konteksnya. Bisa jelaskan bagian tentang “{_safe(prompt, 90)}” yang ingin kamu bahas lebih jauh?"
        ), history.get("topic", "obrolan")

    if text.endswith("?") or re.match(r"^(apa|siapa|kapan|dimana|di mana|bagaimana|gimana|bolehkah|bisakah|apakah)\b", text):
        return (
            f"Kamu sedang menanyakan “{_safe(prompt, 130)}”. Aku ingin memastikan konteksnya dulu supaya jawabanku nggak melenceng. "
            "Ini berkaitan dengan pengalamanmu sendiri atau kamu sedang mencari penjelasan umum?",
            "pertanyaan",
        )

    previous = history.get("last_prompt", "")
    if previous:
        return (
            f"Aku menangkap hal baru dari ceritamu: “{_safe(prompt, 100)}”. "
            f"Sebelumnya kita membahas “{_safe(previous, 90)}”. Apakah keduanya saling berkaitan, atau kamu sedang pindah topik?",
            "obrolan",
        )

    return random.choice((
        f"Menarik, kamu bilang “{_safe(prompt, 130)}”. Apa bagian yang paling penting atau paling ingin kamu ceritakan dari hal itu?",
        f"Aku mau memahami maksudmu dengan tepat soal “{_safe(prompt, 130)}”. Bisa kasih sedikit latar belakangnya?",
        f"Oke, aku simak. Apa yang membuat “{_safe(prompt, 110)}” jadi hal yang ingin kamu bahas sekarang?",
        f"Sepertinya ada cerita di balik “{_safe(prompt, 110)}”. Mulainya dari mana? Ceritakan dengan santai saja.",
    )), "obrolan"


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
        return await _send_or_edit(message, HELP_TEXT)
    if command in ("reset", "clear", "hapus", "mulai ulang"):
        _CONVERSATIONS.pop(key, None)
        return await _send_or_edit(message, "Konteks obrolanmu sudah direset. ✨ Kita mulai dari awal, ya!")

    if key not in _CONVERSATIONS and len(_CONVERSATIONS) >= 1000:
        _CONVERSATIONS.pop(next(iter(_CONVERSATIONS)))
    history = _CONVERSATIONS.setdefault(key, {})
    prompt = prompt[:500]
    answer, topic = _topic_reply(prompt, history)
    if prompt:
        _remember(history, prompt, answer, topic)

    animated = await _send_or_edit(message, "Katsu: (｡•̀ᴗ-)✧\nlagi membaca pesanmu...")
    await asyncio.sleep(0.35)
    await animated.edit_text("Katsu: (•̀ᴗ•́)و\nmencocokkan konteks dan menyusun balasan... ▰▰▱")
    await asyncio.sleep(0.4)
    await animated.edit_text("Katsu: (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧\n" + answer)
