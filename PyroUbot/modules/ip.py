import ipaddress
from html import escape

import aiohttp

from PyroUbot import *


__MODULE__ = "ᴄᴇᴋ ɪᴘ ᴀᴅᴅʀᴇss"
__HELP__ = """
<blockquote><b>Cek IP Address</b>
Perintah: <code>{0}ipaddress [alamat IP]</code>
Menggunakan ipwho.is HTTPS tanpa API key.
</blockquote>
"""


@PY.UBOT("ipaddress")
@PY.TOP_CMD
async def ip_lookup(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Contoh: <code>.ipaddress 8.8.8.8</code>"
        )

    raw_ip = message.command[1].strip()
    try:
        address = ipaddress.ip_address(raw_ip)
    except ValueError:
        return await message.reply_text("❌ Format alamat IP tidak valid.")

    if not address.is_global:
        return await message.reply_text("❌ Hanya alamat IP publik yang dapat diperiksa.")

    status = await message.reply_text("🌐 Sedang memeriksa informasi IP...")
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(f"https://ipwho.is/{address}") as response:
                response.raise_for_status()
                data = await response.json()

        if not data.get("success"):
            raise RuntimeError(data.get("message") or "Informasi IP tidak tersedia.")

        timezone = data.get("timezone") or {}
        connection = data.get("connection") or {}
        fields = (
            ("IP", data.get("ip")),
            ("Negara", data.get("country")),
            ("Kode negara", data.get("country_code")),
            ("Wilayah", data.get("region")),
            ("Kota", data.get("city")),
            ("Kode pos", data.get("postal")),
            ("Zona waktu", timezone.get("id")),
            ("ISP", connection.get("isp")),
            ("Organisasi", connection.get("org")),
            ("ASN", connection.get("asn")),
        )
        lines = ["🌐 <b>HASIL CEK IP ADDRESS</b>"]
        for label, value in fields:
            if value:
                lines.append(f"• {label}: <b>{escape(str(value))}</b>")
        lines.append("\n<i>Perkiraan lokasi IP bukan alamat rumah dan dapat meleset, terutama pada VPN atau jaringan seluler.</i>")
        lines.append("<i>Sumber: ipwho.is</i>")
        await status.edit_text("\n".join(lines), disable_web_page_preview=True)

    except Exception as error:
        await status.edit_text(
            f"❌ Gagal memeriksa IP: <code>{escape(str(error)[:300])}</code>"
        )
