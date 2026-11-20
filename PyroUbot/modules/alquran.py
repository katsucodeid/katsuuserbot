from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴀʟǫᴜʀᴀɴ"
__HELP__ = """
<blockquote><b>Al-Qur'an</b>
Perintah: <code>{0}alquran [nomor surah] [nomor ayat]</code>
Contoh: <code>{0}alquran 1 2</code>

Mengambil teks Arab, terjemahan Indonesia, dan audio dari AlQuran Cloud.
</blockquote>
"""


async def alquran(surah, ayat):
    if not 1 <= surah <= 114:
        raise ValueError("Nomor surah harus antara 1 sampai 114.")

    timeout = aiohttp.ClientTimeout(total=18)
    url = f"https://api.alquran.cloud/v1/ayah/{surah}:{ayat}/editions/quran-uthmani,id.indonesian"
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url) as response:
            response.raise_for_status()
            payload = await response.json()

    if payload.get("code") != 200:
        raise RuntimeError(payload.get("status") or "Ayat tidak ditemukan.")

    editions = payload.get("data") or []
    if len(editions) < 2:
        raise RuntimeError("Teks Arab atau terjemahan Indonesia tidak tersedia.")

    arabic, translation = editions[0], editions[1]
    global_number = arabic.get("number")
    surah_info = arabic.get("surah", {})
    return {
        "surah": surah_info.get("englishName", f"Surah {surah}"),
        "surah_arabic": surah_info.get("name", ""),
        "arab": arabic.get("text", ""),
        "terjemahan": translation.get("text", ""),
        "number": global_number,
        "number_in_surah": arabic.get("numberInSurah", ayat),
        "audio": (
            f"https://cdn.islamic.network/quran/audio/128/ar.alafasy/{global_number}.mp3"
            if global_number else None
        ),
    }


@PY.UBOT("alquran")
async def send_quran(client, message):
    if len(message.command) < 3:
        return await message.reply_text(
            "Contoh: <code>.alquran 1 2</code> — Surah Al-Fatihah ayat 2."
        )

    try:
        surah, ayat = int(message.command[1]), int(message.command[2])
        result = await alquran(surah, ayat)

        text = (
            f"📖 <b>{escape(result['surah'])} ({surah}:{result['number_in_surah']})</b>\n"
            f"<i>{escape(result['surah_arabic'])}</i>\n\n"
            "<b>القرآن الكريم</b>\n"
            f"{result['arab']}\n\n"
            "<b>Terjemahan Indonesia</b>\n"
            f"{escape(result['terjemahan'])}\n\n"
            "<i>Sumber teks dan terjemahan: AlQuran Cloud.</i>"
        )
        await message.reply_text(text, disable_web_page_preview=True)

        if result.get("audio"):
            try:
                await client.send_audio(
                    chat_id=message.chat.id,
                    audio=result["audio"],
                    caption=f"🎧 {result['surah']} ayat {result['number_in_surah']} — Mishary Alafasy",
                    title=f"{result['surah']} ayat {result['number_in_surah']}",
                    performer="Mishary Rashid Alafasy",
                    reply_to_message_id=message.id,
                )
            except Exception as audio_error:
                await message.reply_text(
                    f"Audio belum dapat dikirim. <a href=\"{escape(result['audio'], quote=True)}\">Buka audio ayat</a>"
                )

    except Exception as error:
        await message.reply_text(
            f"❌ Gagal mengambil ayat: <code>{escape(str(error)[:300])}</code>"
        )
