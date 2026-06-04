import os
import sys
from datetime import datetime

import psutil
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *

__MODULE__ = "quick_panel_admin"
__HELP__ = """
<blockquote><b>Bantuan Untuk Quick Panel Admin

Perintah: <code>{0}paneladmin</code>
Membuka panel admin cepat (inline buttons).

Bot command: <code>/paneladmin</code>
Membuka panel admin cepat dari bot (private chat).</b></blockquote>
"""


def format_uptime() -> str:
    process = psutil.Process(os.getpid())
    uptime_seconds = int(datetime.now().timestamp() - process.create_time())
    days, rem = divmod(uptime_seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{days}d {hours}h {minutes}m {seconds}s"


def is_owner_compat(user_id: int) -> bool:
    owner_checker = globals().get("is_owner")
    if callable(owner_checker):
        return bool(owner_checker(user_id))

    owner_id = globals().get("OWNER_ID")
    if owner_id is not None and int(user_id) == int(owner_id):
        return True

    additional_owner_ids = globals().get("ADDITIONAL_OWNER_IDS", []) or []
    try:
        return int(user_id) in [int(x) for x in additional_owner_ids]
    except Exception:
        return False


async def can_access_panel(client, user_id: int) -> bool:
    return is_owner_compat(user_id)


async def build_panel_text() -> str:
    cpu = psutil.cpu_percent(interval=0.5)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    active_userbots = len(ubot._ubot)
    active_ids = ", ".join(str(x) for x in ubot._get_my_id[:10]) or "-"

    return (
        "<b>⚙️ Quick Panel Admin</b>\n\n"
        f"<b>🕒 Uptime:</b> <code>{format_uptime()}</code>\n"
        f"<b>🖥 CPU:</b> <code>{cpu}%</code>\n"
        f"<b>🧠 RAM:</b> <code>{memory.percent}%</code>\n"
        f"<b>💾 Disk:</b> <code>{disk.percent}%</code>\n"
        f"<b>🤖 Active Userbots:</b> <code>{active_userbots}</code>\n"
        f"<b>🆔 Sample IDs:</b> <code>{active_ids}</code>\n"
    )


async def build_panel_markup() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton("🔄 Refresh", callback_data="qpanel_refresh"),
            InlineKeyboardButton("📊 Detail", callback_data="qpanel_detail"),
        ],
        [
            InlineKeyboardButton("🤖 List Userbot", callback_data="qpanel_userbots"),
            InlineKeyboardButton("🔑 Detail Userbot", callback_data="qpanel_ubotdetail_0"),
        ],
        [
            InlineKeyboardButton("♻️ Restart", callback_data="qpanel_restart"),
            InlineKeyboardButton("📦 Export Session", callback_data="qpanel_exportsessions"),
        ],
        [
            InlineKeyboardButton("❌ Tutup", callback_data="qpanel_close"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


def build_ubotdetail_markup(index: int, total: int) -> InlineKeyboardMarkup:
    nav_buttons = []

    if index > 0:
        nav_buttons.append(
            InlineKeyboardButton("⬅️ Sebelumnya", callback_data=f"qpanel_ubotdetail_{index - 1}")
        )
    if index < total - 1:
        nav_buttons.append(
            InlineKeyboardButton("Berikutnya ➡️", callback_data=f"qpanel_ubotdetail_{index + 1}")
        )

    buttons = []
    if nav_buttons:
        buttons.append(nav_buttons)

    buttons.append(
        [InlineKeyboardButton("🔙 Kembali ke Panel", callback_data="qpanel_refresh")]
    )

    return InlineKeyboardMarkup(buttons)


async def get_active_userbot_detail(index: int) -> dict | None:
    active_clients = ubot._ubot
    if not active_clients or index < 0 or index >= len(active_clients):
        return None

    client = active_clients[index]

    try:
        me = client.me
        first_name = me.first_name or ""
        last_name = me.last_name or ""
        full_name = (first_name + " " + last_name).strip()
        username = f"@{me.username}" if me.username else "-"
        user_id = me.id
    except Exception:
        full_name = "Tidak diketahui"
        username = "-"
        user_id = ubot._get_my_id[index] if index < len(ubot._get_my_id) else "-"

    try:
        session_string = await client.export_session_string()
    except Exception:
        session_string = "Gagal mengambil string session"

    return {
        "full_name": full_name,
        "username": username,
        "user_id": user_id,
        "session_string": session_string,
        "index": index,
        "total": len(active_clients),
    }


async def build_ubotdetail_text(detail: dict) -> str:
    index = detail["index"]
    total = detail["total"]
    full_name = detail["full_name"]
    username = detail["username"]
    user_id = detail["user_id"]
    session_string = detail["session_string"]

    text = (
        f"<b>🔑 Detail Userbot Aktif [{index + 1}/{total}]</b>\n\n"
        f"<b>👤 Nama:</b> <code>{full_name}</code>\n"
        f"<b>📛 Username:</b> {username}\n"
        f"<b>🆔 User ID:</b> <code>{user_id}</code>\n\n"
        f"<b>🗝 String Session:</b>\n"
        f"<code>{session_string}</code>"
    )

    return text


@PY.UBOT("paneladmin")
@PY.TOP_CMD
async def paneladmin_ubot(client, message):
    user_id = message.from_user.id
    if not await can_access_panel(client, user_id):
        return await message.reply_text("❌ Quick Panel Admin hanya untuk owner.")

    text = await build_panel_text()
    await message.reply_text(text, reply_markup=await build_panel_markup())


@PY.BOT("paneladmin")
@PY.PRIVATE
async def paneladmin_bot(client, message):
    user_id = message.from_user.id
    if not await can_access_panel(client, user_id):
        return await message.reply_text("❌ Quick Panel Admin hanya untuk owner.")

    text = await build_panel_text()
    await message.reply_text(text, reply_markup=await build_panel_markup())


@PY.CALLBACK("^qpanel_")
async def paneladmin_callbacks(client, callback_query):
    user_id = callback_query.from_user.id
    if not await can_access_panel(client, user_id):
        return await callback_query.answer("❌ Quick Panel Admin khusus owner.", show_alert=True)

    action = callback_query.data.split("_", maxsplit=1)[1]

    if action == "close":
        await callback_query.message.delete()
        return

    if action == "restart":
        await callback_query.answer("♻️ Restarting...", show_alert=False)
        await callback_query.message.edit_text("<b>♻️ Sistem sedang restart...</b>")
        os.execl(sys.executable, sys.executable, "-m", "PyroUbot")
        return

    if action == "exportsessions":
        await callback_query.answer("⏳ Menyiapkan export session...", show_alert=False)

        active_clients = ubot._ubot
        if not active_clients:
            await callback_query.answer("⚠️ Tidak ada userbot aktif.", show_alert=True)
            return

        lines = [
            "# Export Session Userbot Aktif",
            f"# Total aktif: {len(active_clients)}",
            f"# Dibuat: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            "",
        ]

        for index, active_client in enumerate(active_clients, start=1):
            try:
                me = active_client.me
                username = f"@{me.username}" if me.username else "-"
                full_name = " ".join(
                    x for x in [me.first_name or "", me.last_name or ""] if x
                ).strip() or "Tidak diketahui"
                uid = me.id
            except Exception:
                username = "-"
                full_name = "Tidak diketahui"
                uid = "-"

            try:
                session_string = await active_client.export_session_string()
            except Exception:
                session_string = "Gagal mengambil session string"

            lines.extend(
                [
                    f"[USERBOT {index}]",
                    f"nama={full_name}",
                    f"username={username}",
                    f"user_id={uid}",
                    f"session={session_string}",
                    "",
                ]
            )

        export_filename = f"quick_panel_sessions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(export_filename, "w", encoding="utf-8") as export_file:
            export_file.write("\n".join(lines))

        try:
            await callback_query.message.reply_document(
                export_filename,
                caption="<b>📦 Export session berhasil dibuat.</b>",
            )
            await callback_query.message.edit_text(
                "<b>✅ Export session selesai.</b>",
                reply_markup=await build_panel_markup(),
            )
        finally:
            if os.path.exists(export_filename):
                os.remove(export_filename)
        return

    if action == "detail":
        process = psutil.Process(os.getpid())
        mem_info = process.memory_info()
        thread_count = process.num_threads()
        detail_text = (
            "<b>📊 Detail Sistem</b>\n\n"
            f"<b>PID:</b> <code>{process.pid}</code>\n"
            f"<b>Threads:</b> <code>{thread_count}</code>\n"
            f"<b>RSS:</b> <code>{round(mem_info.rss / (1024**2), 2)} MB</code>\n"
            f"<b>VMS:</b> <code>{round(mem_info.vms / (1024**2), 2)} MB</code>\n"
            f"<b>Uptime:</b> <code>{format_uptime()}</code>\n"
            f"<b>Waktu:</b> <code>{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}</code>\n"
        )
        await callback_query.message.edit_text(
            detail_text,
            reply_markup=await build_panel_markup(),
        )
        return

    if action == "userbots":
        total = len(ubot._ubot)
        if total == 0:
            userbot_text = "<b>🤖 List Userbot</b>\n\nTidak ada userbot aktif."
        else:
            lines = ["<b>🤖 List Userbot Aktif</b>\n"]
            for index, userbot_id in enumerate(ubot._get_my_id[:30], start=1):
                lines.append(f"{index}. <code>{userbot_id}</code>")
            if total > 30:
                lines.append(f"\n... dan {total - 30} userbot lainnya")
            userbot_text = "\n".join(lines)

        await callback_query.message.edit_text(
            userbot_text,
            reply_markup=await build_panel_markup(),
        )
        return

    if action.startswith("ubotdetail"):
        parts = action.split("_")
        try:
            idx = int(parts[1]) if len(parts) > 1 else 0
        except (ValueError, IndexError):
            idx = 0

        total_active = len(ubot._ubot)

        if total_active == 0:
            await callback_query.answer("⚠️ Tidak ada userbot aktif saat ini.", show_alert=True)
            return

        if idx < 0 or idx >= total_active:
            await callback_query.answer("⚠️ Indeks tidak valid.", show_alert=True)
            return

        await callback_query.answer("⏳ Mengambil data userbot...", show_alert=False)

        detail = await get_active_userbot_detail(idx)

        if detail is None:
            await callback_query.answer("⚠️ Gagal mengambil detail userbot.", show_alert=True)
            return

        text = await build_ubotdetail_text(detail)
        markup = build_ubotdetail_markup(idx, total_active)

        await callback_query.message.edit_text(
            text,
            reply_markup=markup,
        )
        return

    text = await build_panel_text()
    await callback_query.message.edit_text(text, reply_markup=await build_panel_markup())
    await callback_query.answer("✅ Panel diperbarui", show_alert=False)
