import asyncio
import html
import json
import platform
import signal
import socket
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from PyroUbot import *


RESTART_NOTICE = Path(__file__).resolve().parent.parent / ".katsu_restart_notice.json"


def _get_memory_info():
    """Return total and available memory in GiB when the host exposes /proc."""
    try:
        values = {}
        with open("/proc/meminfo", encoding="utf-8") as memory_file:
            for line in memory_file:
                key, value = line.split(":", 1)
                if key in ("MemTotal", "MemAvailable"):
                    values[key] = int(value.strip().split()[0])
        total = values.get("MemTotal")
        available = values.get("MemAvailable")
        if total is None:
            return "Tidak tersedia"
        result = f"{total / 1024 / 1024:.2f} GB total"
        if available is not None:
            result += f" · {available / 1024 / 1024:.2f} GB tersedia"
        return result
    except (OSError, ValueError):
        return "Tidak tersedia"


def _get_pyrogram_version():
    try:
        return version("Pyrogram")
    except PackageNotFoundError:
        try:
            import pyrogram
            return getattr(pyrogram, "__version__", "Tidak diketahui")
        except Exception:
            return "Tidak diketahui"


def _build_startup_notice():
    try:
        os_name = platform.freedesktop_os_release().get("PRETTY_NAME", platform.platform())
    except (AttributeError, OSError):
        os_name = platform.platform()

    hostname = socket.gethostname() or "Tidak diketahui"
    architecture = platform.machine() or "Tidak diketahui"
    cpu_count = os.cpu_count() or "Tidak diketahui"

    return (
        "🟢 <b>KATSU USERBOT BERHASIL DIAKTIFKAN</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<b>Runtime</b>\n"
        f"• Python: <code>{html.escape(platform.python_version())}</code>\n"
        f"• Pyrogram: <code>{html.escape(_get_pyrogram_version())}</code>\n"
        f"• Interpreter: <code>{html.escape(sys.executable)}</code>\n\n"
        "<b>Informasi VPS</b>\n"
        f"• Hostname: <code>{html.escape(hostname)}</code>\n"
        f"• Sistem operasi: <code>{html.escape(os_name)}</code>\n"
        f"• Kernel: <code>{html.escape(platform.release())}</code>\n"
        f"• Arsitektur: <code>{html.escape(architecture)}</code>\n"
        f"• CPU: <code>{cpu_count} core/logical processor</code>\n"
        f"• RAM: <code>{html.escape(_get_memory_info())}</code>\n\n"
        "✅ Bot utama sudah online dan proses pemuatan startup selesai."
    )


async def send_startup_notice():
    owner_ids = list(dict.fromkeys(int(owner_id) for owner_id in OWNER_IDS if owner_id))
    if not owner_ids:
        print("[STARTUP NOTICE] OWNER_ID/OWNER_IDS belum diatur; notifikasi dilewati.")
        return

    notice = _build_startup_notice()
    for owner_id in owner_ids:
        delivered = False
        errors = []

        # Bot API tidak dapat memulai percakapan pribadi sebelum owner menekan
        # /start. Jika demikian, coba kirim melalui sesi userbot yang aktif.
        try:
            await bot.send_message(
                owner_id,
                notice,
                disable_web_page_preview=True,
            )
            delivered = True
            print(f"[STARTUP NOTICE] Notifikasi berhasil dikirim melalui bot utama ke owner {owner_id}.")
        except Exception as error:
            errors.append(f"bot utama: {type(error).__name__}: {error}")

        if not delivered:
            for user_client in list(ubot._ubot):
                try:
                    if int(user_client.me.id) == owner_id:
                        continue
                    await user_client.send_message(
                        owner_id,
                        notice,
                        disable_web_page_preview=True,
                    )
                    delivered = True
                    print(
                        f"[STARTUP NOTICE] Notifikasi berhasil dikirim melalui "
                        f"userbot {user_client.me.id} ke owner {owner_id}."
                    )
                    break
                except Exception as error:
                    errors.append(
                        f"userbot {getattr(user_client.me, 'id', 'unknown')}: "
                        f"{type(error).__name__}: {error}"
                    )

        if not delivered:
            print(
                f"[STARTUP NOTICE] GAGAL mengirim ke owner {owner_id}. "
                "Pastikan OWNER_ID/OWNER_IDS benar dan owner sudah membuka "
                "bot utama dengan /start. Detail: " + " | ".join(errors)
            )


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
    startup_tasks = await asyncio.gather(
        loadPlugins(),
        installPeer(),
        expiredUserbots(),
        return_exceptions=True,
    )
    for task_name, result in zip(
        ("loadPlugins", "installPeer", "expiredUserbots"), startup_tasks
    ):
        if isinstance(result, Exception):
            print(
                f"[STARTUP] {task_name} gagal: "
                f"{type(result).__name__}: {result}"
            )

    # Notifikasi tetap dicoba setelah proses inti online, sekalipun salah satu
    # tugas tambahan startup gagal; kegagalan tersebut sudah tercatat di log.
    await send_startup_notice()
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
