import asyncio
import json
import signal
from pathlib import Path

from PyroUbot import *


RESTART_NOTICE = Path(__file__).resolve().parent.parent / ".katsu_restart_notice.json"


async def send_restart_notice():
    if not RESTART_NOTICE.exists():
        return

    try:
        payload = json.loads(RESTART_NOTICE.read_text(encoding="utf-8"))
    except Exception as error:
        print(f"[RESTART NOTICE] Tidak dapat membaca pemberitahuan: {error}")
        return

    client = None
    if payload.get("client_kind") == "bot":
        client = bot
    else:
        target_id = payload.get("client_id")
        client = next(
            (item for item in ubot._ubot if int(item.me.id) == int(target_id)),
            None,
        )

    notice = (
        "🟢 <b>KATSU USERBOT SUDAH AKTIF KEMBALI</b>\n\n"
        "Pembaruan Git berhasil diterapkan dan proses restart selesai. "
        "Bot sudah kembali online.\n"
        f"Commit: <code>{str(payload.get('new_sha', ''))[:10]}</code>"
    )

    try:
        if client:
            await client.send_message(
                int(payload["chat_id"]),
                notice,
                disable_web_page_preview=True,
            )
        elif payload.get("user_id"):
            await bot.send_message(
                int(payload["user_id"]),
                notice + "\n\n<i>Catatan: akun userbot asal belum berhasil tersambung, jadi pemberitahuan dikirim melalui bot utama.</i>",
                disable_web_page_preview=True,
            )
        else:
            raise RuntimeError("Client asal dan tujuan cadangan tidak tersedia.")

        RESTART_NOTICE.unlink(missing_ok=True)
        print("[RESTART NOTICE] Pemberitahuan sukses dikirim.")
    except Exception as error:
        # File dipertahankan agar pemberitahuan dapat dicoba lagi pada startup berikutnya.
        print(f"[RESTART NOTICE] Pengiriman gagal, akan dicoba lagi: {error}")


async def shutdown(signal, loop):
    print(f"Received exit signal {signal.name}...")
    tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
    [task.cancel() for task in tasks]
    print("Cancelling outstanding tasks")
    await asyncio.gather(*tasks, return_exceptions=True)
    loop.stop()


async def main():
    validate_config()
    await load_dynamic_owners()
    await init_aiohttp_session()
    await bot.start()

    for _ubot in await get_userbots():
        ubot_ = Ubot(**_ubot)
        try:
            await asyncio.wait_for(ubot_.start(), timeout=30)
        except asyncio.TimeoutError:
            # Gangguan jaringan sementara tidak boleh menghapus kredensial userbot.
            print(f"[ɪɴғᴏ]: {int(_ubot['name'])} timeout saat startup; data login tetap disimpan.")
        except Exception as error:
            # Pertahankan session di database agar pengguna dapat mencoba lagi setelah
            # memperbaiki jaringan atau konfigurasi akun.
            print(f"[ɪɴғᴏ]: {int(_ubot['name'])} gagal dimulai; data login tetap disimpan: {error}")

    await bash("rm -rf *session*")
    await asyncio.gather(loadPlugins(), installPeer(), expiredUserbots())

    # Kirim konfirmasi hanya setelah bot utama, userbot, dan plugin selesai dimuat.
    await send_restart_notice()

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for s in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(s, lambda s=s: asyncio.create_task(shutdown(s, loop)))

    try:
        await stop_event.wait()
    except asyncio.CancelledError:
        pass
    finally:
        await bot.stop()


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
