import asyncio
from datetime import datetime

from pyrogram.errors import FloodWait, RPCError
from pyrogram.types import InlineQueryResultArticle, InputTextMessageContent

from PyroUbot import *


__MODULE__ = "ultra_feature"
__HELP__ = """
<blockquote><b>『 ʙᴀɴᴛᴜᴀɴ ᴜʟᴛʀᴀ ғᴇᴀᴛᴜʀᴇs 』</b>

• <b>ᴘᴇʀɪɴᴛᴀʜ:</b> <code>{0}ultrafitur</code>
• <b>ᴘᴇɴᴊᴇʟᴀsᴀɴ:</b> buka panel semua fitur Super Ultra.

• <b>ᴘʀᴏᴍᴏᴛᴇ:</b> <code>{0}dbpromo</code>, <code>{0}setpromo</code>, <code>{0}autopromote</code>
• <b>ᴘᴇɴᴊᴇʟᴀsᴀɴ:</b> simpan target grup, atur teks/jeda, lalu jalankan promosi otomatis.

• <b>ᴛᴏᴏʟs:</b> <code>{0}ultraping</code>, <code>{0}ultrastatus</code>, <code>{0}ultraid</code>, <code>{0}ultraclean</code>, <code>{0}ultracopy</code>, <code>{0}ultraaudit</code>, <code>{0}ultrarelay</code>
• <b>ᴘᴇɴᴊᴇʟᴀsᴀɴ:</b> cek ping/status/ID, bersihkan pesan, salin pesan, audit akun, dan relay dari Saved Messages.

• <b>sᴜᴅᴏ:</b> <code>{0}usudoadd</code>, <code>{0}usudodel</code>, <code>{0}usudolist</code>
• <b>ᴘᴇɴᴊᴇʟᴀsᴀɴ:</b> kelola sudo user khusus akun Super Ultra.
</blockquote>
"""

PM_TASKS = set()
PROMO_WATERMARK_TEXT = "Project @NovusUserbot"
PROMO_WATERMARK = f"<blockquote>{PROMO_WATERMARK_TEXT}</blockquote>"
PROMO_MAX_TEXT_LENGTH = 4096
PROMO_SAFE_MARGIN = 32


async def is_ultra_user(user_id: int) -> bool:
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    return user_id in ultra_users


async def is_premium_or_ultra_user(user_id: int) -> bool:
    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    return user_id in premium_users or await is_ultra_user(user_id)


def normalize_promo_text(text: str) -> str:
    return (text or "").strip()


def add_promo_watermark(text: str) -> str:
    text = normalize_promo_text(text)
    reserved_length = len(PROMO_WATERMARK) + PROMO_SAFE_MARGIN
    if len(text) + reserved_length > PROMO_MAX_TEXT_LENGTH:
        text = text[: PROMO_MAX_TEXT_LENGTH - reserved_length].rstrip()
    return f"{text}\n\n{PROMO_WATERMARK}"


async def sleep_with_stop(user_id: int, delay: int):
    for _ in range(max(1, int(delay))):
        if user_id not in PM_TASKS:
            break
        await asyncio.sleep(1)


def promo_access(func):
    async def wrapper(client, message):
        if not await is_premium_or_ultra_user(client.me.id):
            return await message.reply_text(
                "<emoji id=6113891550788324241>❌</emoji>sorry ! this acces only for [Premium/SuperUltra]"
            )
        return await func(client, message)

    return wrapper


ULTRA_FEATURE_CATEGORIES = {
    "promote": {
        "title": "📢 Auto Promote",
        "note": "Bisa digunakan Premium dan Super Ultra. Khusus Super Ultra mengirim promosi tanpa watermark.",
        "items": [
            ("dbpromo", "Simpan grup aktif sebagai target auto promote."),
            ("setpromo [teks]", "Simpan teks/caption promosi; bisa juga reply pesan."),
            ("setpromo time [detik]", "Atur jeda pengiriman promosi ke setiap grup."),
            ("autopromote", "Mulai atau hentikan auto promote ke database grup."),
        ],
    },
    "tools": {
        "title": "🛠 Ultra Tools",
        "note": "Tools eksklusif Super Ultra untuk audit, salin, relay, dan bersih-bersih pesan.",
        "items": [
            ("ultrafitur", "Buka panel tombol semua fitur Super Ultra beserta penjelasannya."),
            ("ultraping", "Cek latency/ping userbot mode Super Ultra."),
            ("ultrastatus", "Tampilkan status akun, username, ID, Telegram Premium, dan tier bot."),
            ("ultraid", "Lihat ID akun, chat, dan target dari pesan reply."),
            ("ultraclean [jumlah]", "Hapus pesan milik sendiri pada chat aktif sampai jumlah tertentu."),
            ("ultracopy [link]", "Salin pesan dari deep-link tg://openmessage."),
            ("ultrarelay [jumlah]", "Relay pesan terbaru dari Saved Messages ke chat aktif."),
            ("ultraaudit", "Audit masa aktif, tier, sudo Ultra, dan status Telegram Premium."),
        ],
    },
    "sudo": {
        "title": "👥 Ultra Sudo",
        "note": "Kelola sudo user khusus akun Super Ultra.",
        "items": [
            ("usudoadd [reply/user_id/username]", "Tambahkan user sebagai sudo akun Ultra."),
            ("usudodel [reply/user_id/username]", "Hapus user dari daftar sudo akun Ultra."),
            ("usudolist", "Tampilkan semua sudo user akun Ultra."),
        ],
    },
}


def ultra_feature_keyboard():
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("📋 Semua Fitur", callback_data="ultra_menu_all")],
            [
                InlineKeyboardButton("📢 Promote", callback_data="ultra_menu_promote"),
                InlineKeyboardButton("🛠 Tools", callback_data="ultra_menu_tools"),
            ],
            [InlineKeyboardButton("👥 Sudo", callback_data="ultra_menu_sudo")],
        ]
    )


def ultra_back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Kembali", callback_data="ultra_menu_home")]])


async def has_ultra_access(user_id: int) -> bool:
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS") or []
    return user_id == OWNER_ID or user_id in admin_users or user_id in ultra_users


async def get_user_prefix(user_id: int) -> str:
    prefixes = await ubot.get_prefix(user_id)
    return prefixes[0] if prefixes else "."


def build_ultra_home_text() -> str:
    total_features = sum(len(category["items"]) for category in ULTRA_FEATURE_CATEGORIES.values())
    return (
        "🚀 <b>Panel Fitur Super Ultra</b>\n\n"
        f"Tersedia <b>{total_features}</b> fitur Super Ultra yang bisa dilihat lewat tombol di bawah.\n"
        "<blockquote>Tekan kategori untuk melihat daftar command lengkap beserta penjelasannya.</blockquote>\n\n"
        "• 📋 <b>Semua Fitur</b> - ringkasan semua command Super Ultra\n"
        "• 📢 <b>Auto Promote</b> - promosi otomatis tanpa watermark untuk Super Ultra\n"
        "• 🛠 <b>Ultra Tools</b> - tools audit, copy, relay, ID, dan clean\n"
        "• 👥 <b>Ultra Sudo</b> - kelola sudo khusus akun Ultra"
    )


def build_ultra_category_text(category_key: str, prefix: str) -> str:
    category = ULTRA_FEATURE_CATEGORIES[category_key]
    lines = [
        f"{category['title']} <b>Super Ultra</b>",
        f"<blockquote>{category['note']}</blockquote>",
        "",
    ]
    for command, description in category["items"]:
        lines.append(f"• <code>{prefix}{command}</code>")
        lines.append(f"  └ {description}")
    return "\n".join(lines)


def build_all_ultra_features_text(prefix: str) -> str:
    lines = [
        "📋 <b>Semua Fitur Super Ultra</b>",
        "<blockquote>Daftar lengkap fitur Super Ultra beserta penjelasan singkat.</blockquote>",
    ]
    for category_key in ("promote", "tools", "sudo"):
        category = ULTRA_FEATURE_CATEGORIES[category_key]
        lines.extend(["", f"<b>{category['title']}</b>"])
        for command, description in category["items"]:
            lines.append(f"• <code>{prefix}{command}</code> - {description}")
    return "\n".join(lines)


@PY.UBOT("ultrafitur")
@PY.ULTRA
async def ultrafitur(client, message):
    try:
        results = await client.get_inline_bot_results(bot.me.username, "ultra_feature")
        return await message.reply_inline_bot_result(results.query_id, results.results[0].id, quote=True)
    except Exception:
        prefix = await get_user_prefix(client.me.id)
        await message.reply_text(
            build_all_ultra_features_text(prefix),
            disable_web_page_preview=True,
        )


@PY.INLINE("^ultra_feature")
async def ultra_feature_inline(client, inline_query):
    if not await has_ultra_access(inline_query.from_user.id):
        return await inline_query.answer(
            [],
            cache_time=1,
            switch_pm_text="Akses khusus Super Ultra",
            switch_pm_parameter="ultra",
        )

    results = [
        InlineQueryResultArticle(
            title="Panel Fitur Super Ultra",
            description="Lihat semua fitur Super Ultra beserta penjelasannya.",
            reply_markup=ultra_feature_keyboard(),
            input_message_content=InputTextMessageContent(build_ultra_home_text()),
        )
    ]
    await inline_query.answer(results, cache_time=1, is_personal=True)


@PY.CALLBACK("^ultra_menu_(home|all|promote|tools|sudo)$")
async def ultra_menu_callback(client, callback_query):
    if not await has_ultra_access(callback_query.from_user.id):
        return await callback_query.answer("Tombol ini khusus pengguna Super Ultra.", True)

    action = callback_query.data.split("ultra_menu_", 1)[1]
    prefix = await get_user_prefix(callback_query.from_user.id)

    if action == "home":
        return await callback_query.edit_message_text(
            build_ultra_home_text(),
            reply_markup=ultra_feature_keyboard(),
            disable_web_page_preview=True,
        )

    if action == "all":
        text = build_all_ultra_features_text(prefix)
    else:
        text = build_ultra_category_text(action, prefix)

    await callback_query.edit_message_text(
        text,
        reply_markup=ultra_back_keyboard(),
        disable_web_page_preview=True,
    )


@PY.UBOT("ultraping")
@PY.ULTRA
async def ultraping(client, message):
    start = datetime.now()
    sent = await message.reply("🚀 memproses ultra ping...")
    end = datetime.now()
    latency = (end - start).microseconds / 1000

    await sent.edit(
        "<b>Ultra Premium Ping</b>\n"
        f"• latency: <code>{latency:.2f} ms</code>\n"
        f"• userbot: <code>{client.me.id}</code>\n"
        "• tier: <b>ULTRA PREMIUM</b>"
    )


@PY.UBOT("ultrastatus")
@PY.ULTRA
async def ultrastatus(client, message):
    me = client.me
    text = (
        "<b>Ultra Premium Status</b>\n"
        f"• nama: <b>{me.first_name} {me.last_name or ''}</b>\n"
        f"• username: <code>@{me.username or '-'}</code>\n"
        f"• id: <code>{me.id}</code>\n"
        f"• premium telegram: <b>{'ya' if me.is_premium else 'tidak'}</b>\n"
        "• tier bot: <b>ULTRA PREMIUM</b>"
    )
    await message.reply_text(text)


@PY.UBOT("ultraid")
@PY.ULTRA
async def ultraid(client, message):
    replied = message.reply_to_message
    target_id = replied.from_user.id if replied and replied.from_user else message.chat.id
    await message.reply_text(
        "<b>Ultra ID Tools</b>\n"
        f"• my id: <code>{client.me.id}</code>\n"
        f"• chat id: <code>{message.chat.id}</code>\n"
        f"• target id: <code>{target_id}</code>"
    )


@PY.UBOT("ultraclean")
@PY.ULTRA
async def ultraclean(client, message):
    args = message.text.split(maxsplit=1)
    limit = 20
    if len(args) > 1 and args[1].isdigit():
        limit = min(int(args[1]), 100)

    deleted = 0
    async for msg in client.get_chat_history(message.chat.id, limit=limit + 10):
        if deleted >= limit:
            break
        if msg.from_user and msg.from_user.id == client.me.id:
            try:
                await client.delete_messages(message.chat.id, msg.id)
                deleted += 1
            except Exception:
                continue

    result = await message.reply_text(
        f"✅ berhasil membersihkan <b>{deleted}</b> pesan milik sendiri (mode Ultra)."
    )
    await asyncio.sleep(3)
    await result.delete()


def parse_openmessage_link(link: str):
    if "tg://openmessage?" not in link:
        return None, None
    try:
        query = link.split("?", 1)[1]
        parts = dict(item.split("=", 1) for item in query.split("&") if "=" in item)
        return int(parts.get("user_id")), int(parts.get("message_id"))
    except Exception:
        return None, None


@PY.UBOT("ultracopy")
@PY.ULTRA
async def ultracopy(client, message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        return await message.reply_text("Gunakan: <code>ultracopy tg://openmessage?user_id=123&message_id=1</code>")

    user_id, msg_id = parse_openmessage_link(args[1].strip())
    if not user_id or not msg_id:
        return await message.reply_text("Link tidak valid. Pastikan format tg://openmessage?user_id=...&message_id=...")

    try:
        msg = await client.get_messages(user_id, msg_id)
        await msg.copy(message.chat.id)
        await message.reply_text("✅ Pesan berhasil disalin dari link openmessage.")
    except Exception as e:
        await message.reply_text(f"❌ Gagal menyalin pesan: <code>{e}</code>")


@PY.UBOT("usudoadd")
@PY.ULTRA
async def usudoadd(client, message):
    msg = await message.reply("memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit("Gunakan: <code>usudoadd [reply/user_id/username]</code>")
    try:
        target = await client.get_users(user_id)
    except Exception as e:
        return await msg.edit(str(e))

    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA") or []
    if target.id in sudo_users:
        return await msg.edit("User sudah menjadi sudo akun Ultra kamu.")
    await add_to_vars(client.me.id, "SUDO_USER", target.id, "ID_NYA")
    await msg.edit(f"✅ berhasil menambahkan [{target.first_name}](tg://user?id={target.id}) sebagai sudo.")


@PY.UBOT("usudodel")
@PY.ULTRA
async def usudodel(client, message):
    msg = await message.reply("memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit("Gunakan: <code>usudodel [reply/user_id/username]</code>")
    try:
        target = await client.get_users(user_id)
    except Exception as e:
        return await msg.edit(str(e))

    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA") or []
    if target.id not in sudo_users:
        return await msg.edit("User tidak ada di daftar sudo akun Ultra kamu.")
    await remove_from_vars(client.me.id, "SUDO_USER", target.id, "ID_NYA")
    await msg.edit(f"✅ berhasil menghapus [{target.first_name}](tg://user?id={target.id}) dari sudo.")


@PY.UBOT("usudolist")
@PY.ULTRA
async def usudolist(client, message):
    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA") or []
    if not sudo_users:
        return await message.reply_text("Daftar sudo akun Ultra kamu masih kosong.")

    lines = []
    for n, user_id in enumerate(sudo_users, 1):
        try:
            user = await client.get_users(int(user_id))
            lines.append(f"{n}. [{user.first_name}](tg://user?id={user.id}) | <code>{user.id}</code>")
        except Exception:
            continue
    if not lines:
        return await message.reply_text("Gagal mengambil daftar sudo.")
    await message.reply_text("<b>Sudo list akun Ultra</b>\n\n" + "\n".join(lines))


@PY.UBOT("ultraaudit")
@PY.ULTRA
async def ultraaudit(client, message):
    exp = await get_expired_date(client.me.id)
    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA") or []
    ultra_users = await get_list_from_vars(client.me.id, "ULTRA_PREM") or []
    prem_users = await get_list_from_vars(client.me.id, "PREM_USERS") or []

    if exp:
        exp_text = exp.strftime("%d-%m-%Y %H:%M:%S")
    else:
        exp_text = "-"

    tier = "Ultra Premium 🚀" if client.me.id in ultra_users else ("Premium ⭐" if client.me.id in prem_users else "Free")
    await message.reply_text(
        "<b>Ultra Audit Report</b>\n"
        f"• user: <b>{client.me.first_name}</b>\n"
        f"• id: <code>{client.me.id}</code>\n"
        f"• tier aktif: <b>{tier}</b>\n"
        f"• expired: <code>{exp_text}</code>\n"
        f"• jumlah sudo ultra: <b>{len(sudo_users)}</b>\n"
        f"• premium telegram: <b>{'ya' if client.me.is_premium else 'tidak'}</b>"
    )


@PY.UBOT("ultrarelay")
@PY.ULTRA
async def ultrarelay(client, message):
    args = message.text.split(maxsplit=1)
    limit = 3
    if len(args) > 1 and args[1].isdigit():
        limit = max(1, min(int(args[1]), 20))

    sent_count = 0
    async for saved_msg in client.get_chat_history("me", limit=limit + 10):
        if sent_count >= limit:
            break
        if saved_msg.empty:
            continue
        try:
            await saved_msg.copy(message.chat.id)
            sent_count += 1
        except Exception:
            continue

    await message.reply_text(
        f"✅ Ultra Relay selesai: <b>{sent_count}</b> pesan dari Saved Messages dikirim ke chat ini."
    )


@PY.UBOT("dbpromo")
@promo_access
@PY.GROUP
async def dbpromo(client, message):
    chat_id = message.chat.id
    database = await get_list_from_vars(client.me.id, "PM_DB_ID") or []
    if chat_id in database:
        return await message.reply_text("✅ Grup ini sudah ada di database promote.")
    await add_to_vars(client.me.id, "PM_DB_ID", chat_id)
    await message.reply_text("✅ Grup ini berhasil ditambahkan ke database promote.")


@PY.UBOT("setpromo")
@promo_access
async def setpromo(client, message):
    args = message.text.split(maxsplit=2)
    if len(args) < 2 and not message.reply_to_message:
        return await message.reply_text("Gunakan: <code>setpromo [teks]</code> / <code>setpromo time [detik]</code> (atau reply pesan)")

    if len(args) >= 3 and args[1].lower() == "time":
        if not args[2].isdigit():
            return await message.reply_text("Delay harus angka detik. Contoh: <code>setpromo time 99</code>")
        delay = max(1, int(args[2]))
        await set_vars(client.me.id, "PM_DELAY", delay)
        return await message.reply_text(f"✅ Delay promote disimpan: <b>{delay}</b> detik.")

    text = None
    if message.reply_to_message:
        text = message.reply_to_message.text or message.reply_to_message.caption
    if not text and len(args) >= 2:
        text = message.text.split(None, 1)[1]

    text = normalize_promo_text(text)
    if not text:
        return await message.reply_text("Teks promote tidak ditemukan. Gunakan text/caption atau reply pesan.")

    await set_vars(client.me.id, "PM_TEXT", text)
    await message.reply_text("✅ Teks promote berhasil disimpan dan menggantikan teks lama.")


@PY.UBOT("autopromote")
@promo_access
async def startpm(client, message):
    if client.me.id in PM_TASKS:
        PM_TASKS.discard(client.me.id)
        return await message.reply_text("⏹ Promote auto dihentikan.")

    text = await get_vars(client.me.id, "PM_TEXT")
    delay = await get_vars(client.me.id, "PM_DELAY") or 99
    db_groups = await get_list_from_vars(client.me.id, "PM_DB_ID") or []
    if not text:
        return await message.reply_text("Set dulu teks promote pakai <code>setpromo [teks]</code> atau reply.")
    if not db_groups:
        return await message.reply_text("Database promote kosong. Tambahkan grup pakai <code>dbpromo</code> dari grup target.")

    is_ultra = await is_ultra_user(client.me.id)
    PM_TASKS.add(client.me.id)
    status = await message.reply_text(
        f"▶️ Promote auto dimulai.\n• total grup: <b>{len(db_groups)}</b>\n• delay: <b>{delay}</b> detik"
        f"\n• watermark: <b>{'tidak ada' if is_ultra else 'aktif'}</b>"
    )
    putaran = 0
    while client.me.id in PM_TASKS:
        ok, fail = 0, 0
        db_groups = await get_list_from_vars(client.me.id, "PM_DB_ID") or []
        delay = await get_vars(client.me.id, "PM_DELAY") or 99
        is_ultra = await is_ultra_user(client.me.id)
        for chat_id in db_groups:
            if client.me.id not in PM_TASKS:
                break
            try:
                text = await get_vars(client.me.id, "PM_TEXT")
                if not text:
                    PM_TASKS.discard(client.me.id)
                    return await status.edit_text("⏹ Promote auto dihentikan karena teks promote kosong.")
                promo_text = normalize_promo_text(text) if is_ultra else add_promo_watermark(text)
                await client.send_message(chat_id, promo_text)
                ok += 1
            except FloodWait as error:
                wait_time = max(1, int(getattr(error, "value", 1)))
                await sleep_with_stop(client.me.id, wait_time)
                fail += 1
            except RPCError:
                fail += 1
            except Exception:
                fail += 1
            await sleep_with_stop(client.me.id, delay)
        putaran += 1
        if client.me.id in PM_TASKS:
            try:
                await status.edit_text(f"✅ putaran {putaran} selesai | sukses: {ok} | gagal: {fail}")
            except RPCError:
                pass
