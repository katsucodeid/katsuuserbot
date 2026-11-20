import asyncio
from html import escape
from urllib.parse import parse_qs, urlparse

import aiohttp
from bs4 import BeautifulSoup

from PyroUbot import *


__MODULE__ = "pencarian web"
__HELP__ = """
<blockquote><b>Pencarian Web</b>
• <code>{0}google [kata kunci]</code>
• <code>{0}gg [kata kunci]</code>

Menggunakan pencarian web DuckDuckGo tanpa API key.
</blockquote>
"""


@PY.UBOT("gg|google|googlesearch")
async def google_search(client, message):
    query = get_arg(message)
    if not query:
        return await message.reply_text("Masukkan kata kunci. Contoh: <code>.google berita teknologi</code>")

    status = await message.reply_text("🔎 Sedang mencari di web...")
    timeout = aiohttp.ClientTimeout(total=18)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) "
            "Gecko/20100101 Firefox/128.0"
        ),
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "id-ID,id;q=0.9,en;q=0.7",
    }

    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query[:450], "kl": "id-id"},
                headers={"Referer": "https://html.duckduckgo.com/"},
            ) as response:
                if response.status != 200:
                    raise RuntimeError(f"Mesin pencari merespons HTTP {response.status}.")
                html = await response.text()

        soup = BeautifulSoup(html, "html.parser")
        if soup.select_one(".anomaly-modal, #anomaly-modal"):
            raise RuntimeError("Pencarian sedang membatasi permintaan otomatis. Coba lagi beberapa saat.")

        results = []
        for item in soup.select(".result"):
            anchor = item.select_one("a.result__a")
            if not anchor:
                continue
            href = anchor.get("href", "")
            parsed = urlparse(href)
            if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
                href = parse_qs(parsed.query).get("uddg", [""])[0]
            if not href.startswith(("https://", "http://")):
                continue
            title = anchor.get_text(" ", strip=True)
            snippet_node = item.select_one(".result__snippet")
            snippet = snippet_node.get_text(" ", strip=True) if snippet_node else ""
            if title:
                results.append((title, href, snippet))
            if len(results) >= 6:
                break

        if not results:
            return await status.edit_text(
                "Tidak ada hasil yang dapat ditampilkan. Mesin pencari mungkin sedang membatasi akses atau kata kunci terlalu spesifik."
            )

        lines = [f"🔎 <b>Hasil pencarian:</b> {escape(query)}\n"]
        for index, (title, href, snippet) in enumerate(results, 1):
            lines.append(
                f"<b>{index}. {escape(title)}</b>\n"
                f"<a href=\"{escape(href, quote=True)}\">Buka sumber</a>\n"
                f"{escape(snippet[:350]) if snippet else 'Tidak ada ringkasan.'}"
            )
        lines.append("\n<i>Mesin pencari: DuckDuckGo</i>")
        output = "\n\n".join(lines)
        await status.edit_text(output[:4000], disable_web_page_preview=True)

    except asyncio.TimeoutError:
        await status.edit_text("⌛ Pencarian kehabisan waktu. Coba lagi beberapa saat.")
    except Exception as error:
        await status.edit_text(f"❌ Pencarian gagal: {escape(str(error)[:350])}")
