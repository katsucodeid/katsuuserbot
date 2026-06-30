import asyncio

import aiohttp
from pyrogram import *
from pyrogram import Client, filters

from PyroUbot import PY

__MODULE__ = "sᴇɴᴅ ᴘʀᴏxʏ"
__HELP__ = """
<blockquote><b>Bantuan Untuk Auto Proxy</b>

Perintah: <code>{0}proxy</code>
Penjelasan: Mengirimkan daftar proxy terbaru dan memperbaruinya setiap 3 menit.</blockquote></b>
"""

PROXY_URL = "https://api.proxyscrape.com/?request=displayproxies&proxytype=http"
UPDATE_INTERVAL_SECONDS = 180
REQUEST_TIMEOUT_SECONDS = 15

latest_proxies = []
_proxy_update_task = None


async def update_proxies():
    global latest_proxies
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS)
    connector = aiohttp.TCPConnector(limit=2, limit_per_host=1, ttl_dns_cache=300, enable_cleanup_closed=True)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        while True:
            try:
                async with session.get(PROXY_URL, ssl=True) as response:
                    if response.status == 200:
                        text = await response.text()
                        latest_proxies = [p for p in text.strip().split("\n") if p]
                    else:
                        print(f"⚠️ Gagal memperbarui proxy: HTTP {response.status}")
            except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as e:
                print(f"⚠️ Gagal memperbarui proxy: {e}")

            await asyncio.sleep(UPDATE_INTERVAL_SECONDS)


@PY.UBOT("proxy")
@PY.TOP_CMD
async def send_proxy_command(client, message):
    if not latest_proxies:
        await message.reply_text("❌ Proxy belum tersedia atau gagal diperbarui.")
        return

    proxy_list = "\n".join(latest_proxies[:100])
    result_text = (
        "🔹 **Proxy Terbaru (Update Tiap 3 Menit)** 🔹\n\n"
        f"<blockquote><b>{proxy_list}</b></blockquote>"
    )
    await message.reply_text(result_text)


def start_proxy_updater():
    global _proxy_update_task
    loop = asyncio.get_event_loop()
    if _proxy_update_task is None or _proxy_update_task.done():
        _proxy_update_task = loop.create_task(update_proxies())


start_proxy_updater()
