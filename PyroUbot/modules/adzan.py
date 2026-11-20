from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴀᴅᴢᴀɴ"
__HELP__ = """
<blockquote><b>Jadwal Shalat</b>
Perintah: <code>{0}adzan Jakarta</code>
Contoh: <code>{0}adzan Bandung, Indonesia</code>

Menggunakan AlAdhan API tanpa API key, dengan metode perhitungan Kementerian Agama Indonesia.
</blockquote>
"""


@PY.UBOT("adzan")
async def adzan(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Sertakan nama kota. Contoh: <code>.adzan Jakarta</code>"
        )

    location = " ".join(message.command[1:]).strip()
    if "," in location:
        city, country = [part.strip() for part in location.split(",", 1)]
        country = country or "Indonesia"
    else:
        city, country = location, "Indonesia"

    status = await message.reply_text("🕌 Sedang mengambil jadwal shalat...")
    try:
        timeout = aiohttp.ClientTimeout(total=18)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                "https://api.aladhan.com/v1/timingsByCity",
                params={"city": city, "country": country, "method": 20},
            ) as response:
                response.raise_for_status()
                payload = await response.json()

        if payload.get("code") != 200 or not payload.get("data"):
            raise RuntimeError(payload.get("status") or "Data jadwal shalat tidak tersedia.")

        data = payload["data"]
        timings = data.get("timings", {})
        date = data.get("date", {}).get("readable", "Hari ini")
        timezone = data.get("meta", {}).get("timezone", "")
        names = (
            ("Subuh", "Fajr"),
            ("Terbit", "Sunrise"),
            ("Zuhur", "Dhuhr"),
            ("Ashar", "Asr"),
            ("Maghrib", "Maghrib"),
            ("Isya", "Isha"),
        )
        lines = [
            f"🕌 <b>JADWAL SHALAT — {escape(city)}, {escape(country)}</b>",
            f"Tanggal: <b>{escape(date)}</b>",
        ]
        if timezone:
            lines.append(f"Zona waktu: <code>{escape(timezone)}</code>")
        lines.append("")
        for label, key in names:
            value = timings.get(key)
            if value:
                lines.append(f"• {label}: <b>{escape(str(value).split()[0])}</b>")
        lines.append("\n<i>Metode perhitungan: Kementerian Agama Indonesia (AlAdhan method 20). Waktu dapat berbeda beberapa menit dari jadwal masjid setempat.</i>")
        await status.edit_text("\n".join(lines), disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            f"❌ Gagal mengambil jadwal shalat: <code>{escape(str(error)[:300])}</code>"
        )
