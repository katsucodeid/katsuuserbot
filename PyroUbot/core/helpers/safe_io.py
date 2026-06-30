import asyncio
import os
from contextlib import suppress

from pyrogram.errors import (
    ChatWriteForbidden,
    FloodWait,
    Forbidden,
    PeerIdInvalid,
    RPCError,
    UserIsBlocked,
)

DOWNLOAD_SEMAPHORE = asyncio.Semaphore(int(os.getenv("NOVUS_DOWNLOAD_LIMIT", "3")))
UPLOAD_SEMAPHORE = asyncio.Semaphore(int(os.getenv("NOVUS_UPLOAD_LIMIT", "3")))


def is_too_many_open_files(error):
    return isinstance(error, OSError) and getattr(error, "errno", None) == 24


async def safe_call(awaitable_factory, *, retries=1, delay=2, default=None, log_prefix="safe_call"):
    """Run a Pyrogram operation without letting known transient/permission errors crash handlers."""
    for attempt in range(retries + 1):
        try:
            return await awaitable_factory()
        except FloodWait as error:
            await asyncio.sleep(int(getattr(error, "value", 1)) + 1)
        except (ChatWriteForbidden, Forbidden, PeerIdInvalid, UserIsBlocked, RPCError) as error:
            print(f"⚠️ {log_prefix}: operasi Telegram dilewati: {error}")
            return default
        except OSError as error:
            if is_too_many_open_files(error) and attempt < retries:
                print(f"⚠️ {log_prefix}: too many open files, retry {attempt + 1}/{retries}")
                await asyncio.sleep(delay)
                continue
            print(f"⚠️ {log_prefix}: operasi file gagal: {error}")
            return default
        except Exception as error:
            print(f"⚠️ {log_prefix}: {error}")
            return default
    return default


async def safe_download_media(client, message, *, file_name=None, retries=1):
    async with DOWNLOAD_SEMAPHORE:
        return await safe_call(
            lambda: client.download_media(message, file_name=file_name) if file_name else client.download_media(message),
            retries=retries,
            log_prefix="download_media",
        )


async def safe_send(method, *args, **kwargs):
    async with UPLOAD_SEMAPHORE:
        return await safe_call(lambda: method(*args, **kwargs), retries=1, log_prefix=getattr(method, "__name__", "send"))


def safe_remove(path):
    if path:
        with suppress(FileNotFoundError, IsADirectoryError, PermissionError):
            os.remove(path)
