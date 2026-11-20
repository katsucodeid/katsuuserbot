from html import escape

from PyroUbot import *


__MODULE__ = "ᴄᴜᴀᴄᴀ"
__HELP__ = """
<blockquote><b>『 CUACA 』</b>
• <code>{0}cuaca Jakarta</code>
• <code>{0}cuaca Bandung, Indonesia</code>

Menampilkan kondisi cuaca terkini dan suhu maksimum/minimum harian.
Sumber data: Open-Meteo (gratis untuk penggunaan non-komersial, tanpa API key).
</blockquote>
"""

WEATHER_CODES = {
    0: "Cerah",
    1: "Cerah berawan",
    2: "Berawan sebagian",
    3: "Mendung",
    45: "Berkabut",
    48: "Kabut tebal",
    51: "Gerimis ringan",
    53: "Gerimis sedang",
    55: "Gerimis lebat",
    56: "Gerimis beku ringan",
    57: "Gerimis beku lebat",
    61: "Hujan ringan",
    63: "Hujan sedang",
    65: "Hujan lebat",
    66: "Hujan beku ringan",
    67: "Hujan beku lebat",
    71: "Salju ringan",
    73: "Salju sedang",
    75: "Salju lebat",
    77: "Butiran salju",
    80: "Hujan lokal ringan",
    81: "Hujan lokal sedang",
    82: "Hujan lokal lebat",
    85: "Hujan salju ringan",
    86: "Hujan salju lebat",
    95: "Badai petir",
    96: "Badai petir dengan hujan es ringan",
    99: "Badai petir dengan hujan es lebat",
}


@PY.UBOT("cuaca")
async def cuaca(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Gunakan format <code>.cuaca nama kota</code>, misalnya <code>.cuaca Jakarta</code>."
        )

    city = " ".join(message.command[1:]).strip()
    status = await message.reply_text("🌤️ Sedang mencari lokasi dan data cuaca...")

    try:
        async with aiosession.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "id", "format": "json"},
            timeout=15,
        ) as response:
            if response.status != 200:
                raise RuntimeError(f"Layanan pencarian lokasi merespons HTTP {response.status}.")
            geo = await response.json()

        results = geo.get("results") or []
        if not results:
            return await status.edit_text(
                f"❌ Lokasi <b>{escape(city)}</b> tidak ditemukan. Coba nama kota yang lebih lengkap."
            )

        place = results[0]
        params = {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "is_day,precipitation,weather_code,wind_speed_10m"
            ),
            "daily": "temperature_2m_max,temperature_2m_min",
            "timezone": "auto",
            "forecast_days": 1,
        }
        async with aiosession.get(
            "https://api.open-meteo.com/v1/forecast",
            params=params,
            timeout=20,
        ) as response:
            if response.status != 200:
                raise RuntimeError(f"Layanan cuaca merespons HTTP {response.status}.")
            data = await response.json()

        current = data.get("current") or {}
        daily = data.get("daily") or {}
        if "temperature_2m" not in current:
            raise RuntimeError("Data cuaca terkini tidak tersedia untuk lokasi tersebut.")

        code = current.get("weather_code")
        description = WEATHER_CODES.get(code, "Kondisi cuaca tidak diketahui")
        location = ", ".join(
            value for value in (
                place.get("name"),
                place.get("admin1"),
                place.get("country"),
            ) if value
        )
        high = (daily.get("temperature_2m_max") or [None])[0]
        low = (daily.get("temperature_2m_min") or [None])[0]
        day_part = "Siang" if current.get("is_day") else "Malam"

        def fmt(value, unit=""):
            return "—" if value is None else f"{value:g}{unit}"

        caption = (
            f"🌦️ <b>CUACA SEKARANG — {location}</b>\n\n"
            f"• Kondisi: <b>{description}</b> ({day_part})\n"
            f"• Suhu: <b>{fmt(current.get('temperature_2m'), '°C')}</b>\n"
            f"• Terasa seperti: {fmt(current.get('apparent_temperature'), '°C')}\n"
            f"• Kelembapan: {fmt(current.get('relative_humidity_2m'), '%')}\n"
            f"• Angin: {fmt(current.get('wind_speed_10m'), ' km/jam')}\n"
            f"• Curah hujan saat ini: {fmt(current.get('precipitation'), ' mm')}\n"
            f"• Suhu tertinggi hari ini: {fmt(high, '°C')}\n"
            f"• Suhu terendah hari ini: {fmt(low, '°C')}\n\n"
            "<i>Data: Open-Meteo · open-meteo.com</i>"
        )
        await status.edit_text(caption, disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            "❌ Gagal mengambil data cuaca. Silakan coba lagi beberapa saat.\n"
            f"<i>Detail: {escape(str(error)[:350])}</i>"
        )
