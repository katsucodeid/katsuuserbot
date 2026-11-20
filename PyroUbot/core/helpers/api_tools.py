import random

import aiohttp

from pyrogram.enums import MessagesFilter


class API:
    @staticmethod
    async def anime_image(category="waifu"):
        """Fetch one SFW anime image with creator/source metadata."""
        timeout = aiohttp.ClientTimeout(total=18)
        headers = {
            "User-Agent": "KatsuUserbot (https://github.com/katsucodeid/katsuuserbot)"
        }
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(f"https://nekos.best/api/v2/{category}") as response:
                response.raise_for_status()
                data = await response.json()

        results = data.get("results") or []
        if not results or not results[0].get("url"):
            raise RuntimeError("Penyedia gambar anime tidak mengembalikan gambar.")
        return results[0]

    @staticmethod
    async def wall(client):
        """Keep the legacy Telegram-channel wallpaper source when available."""
        anime_channel = random.choice(["@animehikarixa", "@Anime_WallpapersHD"])
        try:
            images = [
                anime
                async for anime in client.search_messages(
                    anime_channel, filter=MessagesFilter.PHOTO
                )
            ]
            if images:
                return random.choice(images)
        except Exception:
            pass
        # A public SFW API is used as a fallback instead of failing the command.
        return await API.anime_image("neko")

    @staticmethod
    async def waifu():
        return await API.anime_image("waifu")
