import os
from datetime import datetime, timedelta

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *
from PyroUbot.config import get_missing_required_env, is_owner

__MODULE__ = "owner suite"
__HELP__ = """
<blockquote><b>Bantuan Owner Suite</b>

Perintah owner:
<code>{0}ownercmd</code> - menu perintah khusus owner dengan tombol kategori
<code>{0}addowner</code> [user_id] - angkat user menjadi owner
<code>{0}getowners</code> - lihat daftar owner aktif
<code>{0}ownerpanel</code> - dashboard bisnis dan operasional
<code>{0}securitycheck</code> - cek konfigurasi sensitif
<code>{0}customer</code> [id/username] - profil customer 360
<code>{0}invoice</code> [id/username] [premium/ultra] [bulan] [nominal] - buat invoice manual
<code>{0}approvecustom</code> [user_id] [premium/ultra] [bulan] - setujui bukti bayar dengan durasi custom (1–1.200 bulan); tombol Unlimited tersedia pada bukti bayar
<code>{0}auditlog</code> - lihat audit owner terbaru
<code>{0}health</code> - status singkat userbot aktif
<code>{0}obc</code> [all/premium/ultra/trial/expired] [teks/reply] - broadcast segmentasi
<code>{0}ownersaran</code> - rekomendasi fitur lanjutan untuk owner</blockquote></b>
"""


def _format_dt(value):
    if not value:
        return "-"
    return value.strftime("%d-%m-%Y %H:%M") if hasattr(value, "strftime") else str(value)


def _now_for(expire_date):
    return datetime.now(expire_date.tzinfo) if getattr(expire_date, "tzinfo", None) else datetime.now()


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


async def _safe_user_label(client, user_id):
    try:
        user = await client.get_users(user_id)
        return f"{user.first_name} {user.last_name or ''}".strip(), user.id
    except Exception:
        fallback_id = _safe_int(user_id)
        if fallback_id is None:
            raise
        return str(user_id), fallback_id


async def _collect_owner_stats():
    saved_users = await get_list_from_vars(bot.me.id, "SAVED_USERS")
    prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")
    trial_users = await get_list_from_vars(bot.me.id, "TRIAL_USERS")
    seller_users = await get_list_from_vars(bot.me.id, "SELER_USERS")
    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")
    userbots_db = await get_userbots()
    invoice_summary = await get_invoice_summary()

    expired_count = 0
    expiring_soon = 0
    no_expiry = 0
    now = datetime.now()
    checked_ids = set(prem_users + ultra_users + trial_users)
    for userbot_data in userbots_db:
        userbot_id = _safe_int(userbot_data.get("name"))
        if userbot_id is not None:
            checked_ids.add(userbot_id)
    for user_id in checked_ids:
        user_id = _safe_int(user_id)
        if user_id is None:
            continue
        exp = await get_expired_date(user_id)
        if not exp:
            no_expiry += 1
            continue
        compare_now = _now_for(exp)
        if exp <= compare_now:
            expired_count += 1
        elif exp <= compare_now + timedelta(days=7):
            expiring_soon += 1

    paid_summary = invoice_summary.get("paid", {})
    pending_summary = invoice_summary.get("pending", {})

    return {
        "saved": len(saved_users),
        "active_ubot": len(ubot._ubot),
        "db_ubot": len(userbots_db),
        "premium": len(prem_users),
        "ultra": len(ultra_users),
        "trial": len(trial_users),
        "seller": len(seller_users),
        "admin": len(admin_users),
        "expired": expired_count,
        "expiring_soon": expiring_soon,
        "no_expiry": no_expiry,
        "paid_invoice": paid_summary.get("count", 0),
        "paid_amount": paid_summary.get("amount", 0),
        "pending_invoice": pending_summary.get("count", 0),
        "pending_amount": pending_summary.get("amount", 0),
        "checked_at": now.strftime("%d-%m-%Y %H:%M:%S"),
    }


async def _render_owner_panel():
    stats = await _collect_owner_stats()
    return f"""
<blockquote><b>📊 OWNER PANEL</b>

<b>👥 Customer</b>
• Saved users: <code>{stats['saved']}</code>
• Premium: <code>{stats['premium']}</code>
• Ultra: <code>{stats['ultra']}</code>
• Trial: <code>{stats['trial']}</code>

<b>🤖 Userbot</b>
• Aktif runtime: <code>{stats['active_ubot']}</code>
• Tersimpan DB: <code>{stats['db_ubot']}</code>
• Tanpa expired date: <code>{stats['no_expiry']}</code>

<b>⏰ Retention</b>
• Expired: <code>{stats['expired']}</code>
• Akan expired ≤ 7 hari: <code>{stats['expiring_soon']}</code>

<b>💳 Invoice</b>
• Paid: <code>{stats['paid_invoice']}</code> / <code>{stats['paid_amount']}</code>
• Pending: <code>{stats['pending_invoice']}</code> / <code>{stats['pending_amount']}</code>

<b>🧑‍💼 Tim</b>
• Admin: <code>{stats['admin']}</code>
• Seller: <code>{stats['seller']}</code>

<i>Update: {stats['checked_at']}</i></blockquote>
"""


OWNER_MENU_SECTIONS = {
    "customer": {
        "title": "👥 CUSTOMER & ROLE",
        "items": [
            ("customer [id/username]", "Profil customer 360: plan, role, prefix, masa aktif."),
            ("prem [id/username] [bulan]", "Aktifkan paket premium untuk customer."),
            ("unprem [id/username]", "Cabut premium dan hapus sesi userbot customer."),
            ("getprem", "Tampilkan daftar customer premium."),
            ("seles / unseles [id]", "Tambah atau hapus reseller."),
            ("getseles", "Lihat daftar reseller aktif."),
            ("addadmin / unadmin [id]", "Kelola admin internal."),
            ("getadmin", "Lihat daftar admin internal."),
            ("addowner [user_id]", "Angkat user menjadi owner permanen dengan akses penuh dan hak tanpa kedaluwarsa."),
            ("getowners", "Tampilkan semua owner aktif yang tersimpan di MongoDB."),
            ("getowners", "Lihat seluruh owner aktif."),
        ],
    },
    "billing": {
        "title": "💳 BILLING & RETENTION",
        "items": [
            ("invoice [id] premium|ultra [bulan] [nominal]", "Buat invoice manual untuk transaksi offline."),
            ("approvecustom [id] premium|ultra [bulan]", "Setujui bukti pembayaran dengan durasi custom hingga 1.200 bulan; tombol Unlimited tersedia pada bukti pembayaran."),
            ("auditlog", "Pantau aktivitas penting owner/admin."),
            ("ownerpanel", "Lihat ringkasan paid/pending invoice, expired, dan tim."),
            ("setdiskon [persen] [minimal_ribu]", "Atur diskon otomatis berdasarkan persentase dan batas harga."),
            ("approvecustom [id] premium|ultra [bulan]", "Setujui bukti pembayaran dengan durasi custom hingga 1.200 bulan; tombol Unlimited tersedia pada bukti pembayaran."),
            ("paymentmode / modebayar", "Pilih pembayaran otomatis Pakasir atau verifikasi QRIS manual."),
            ("pakasirpending", "Lihat invoice Pakasir yang masih menunggu pembayaran."),
            ("pakasirsim [order_id]", "Kirim simulasi pembayaran Pakasir untuk pengujian."),
            ("addpromo [kode] [days|percent|fixed] [nilai]", "Buat kode promo bonus hari, diskon persen, atau potongan nominal."),
            ("delpromo [kode]", "Hapus kode promo."),
            ("listpromo", "Lihat semua kode promo aktif."),
            ("payment", "Tampilkan instruksi pembayaran ke user."),
            ("cekprem [id]", "Cek masa aktif premium customer bila modul tersedia."),
        ],
    },
    "broadcast": {
        "title": "📣 BROADCAST & MARKETING",
        "items": [
            ("obc all|premium|ultra|trial|expired [teks/reply]", "Broadcast segmentasi customer."),
            ("gicast [teks/reply]", "Broadcast global lewat userbot aktif."),
            ("kepogrup", "Audit grup yang ditempati userbot owner."),
            ("broadcast", "Broadcast umum via modul broadcast."),
            ("broadcastbot", "Broadcast via bot utama bila modul aktif."),
        ],
    },
    "system": {
        "title": "🛠 SISTEM & KEAMANAN",
        "items": [
            ("securitycheck", "Cek env wajib, log channel, dan modul sensitif."),
            ("getowners / addowner", "Kelola daftar owner tambahan yang memiliki akses setara owner utama."),
            ("health", "Lihat status singkat userbot aktif di runtime."),
            ("restart", "Restart service bila modul updater/control menyediakan."),
            ("update", "Update source code bila modul updater aktif."),
            ("logs", "Ambil log error/runtime bila modul logs aktif."),
            ("eval", "Eksekusi kode khusus owner; gunakan hanya saat perlu."),
        ],
    },
}


OWNER_FEATURES = {
    "ownerpanel": {
        "title": "📊 Owner Panel",
        "command": "ownerpanel",
        "description": "Dashboard bisnis dan operasional: jumlah customer, userbot aktif, invoice, expired, dan tim; hanya owner yang dapat membukanya.",
        "button_based": True,
    },
    "paymentmode": {
        "title": "💳 Mode Bayar",
        "command": "paymentmode / modebayar",
        "description": "Atur mode pembayaran userbot antara otomatis Pakasir dan manual QRIS.",
        "button_based": True,
    },
    "customer": {
        "title": "👥 Customer",
        "command": "customer [id/username]",
        "description": "Menampilkan profil customer 360: paket, role, prefix, dan masa aktif.",
        "button_based": False,
    },
    "premium": {
        "title": "⭐ Premium",
        "command": "prem / unprem / getprem",
        "description": "Kelola status premium customer, cabut akses, dan lihat daftar customer premium.",
        "button_based": False,
    },
    "team": {
        "title": "🧑‍💼 Tim",
        "command": "seles / unseles / addadmin / unadmin",
        "description": "Kelola reseller dan admin internal bot.",
        "button_based": False,
    },
    "invoice": {
        "title": "🧾 Invoice",
        "command": "invoice / approvecustom [id] [tier] [durasi]",
        "description": "Buat invoice manual, setujui bukti pembayaran, pilih durasi custom hingga 1.200 bulan atau unlimited, dan arsipkan transaksi.",
        "button_based": False,
    },
    "auditlog": {
        "title": "📜 Audit Log",
        "command": "auditlog",
        "description": "Lihat catatan aktivitas penting owner/admin terbaru.",
        "button_based": True,
    },
    "broadcast": {
        "title": "📣 Broadcast",
        "command": "obc / gicast / broadcastbot",
        "description": "Kirim broadcast segmentasi customer atau broadcast via userbot/bot utama.",
        "button_based": False,
    },
    "security": {
        "title": "🔐 Security",
        "command": "securitycheck",
        "description": "Cek konfigurasi sensitif, env wajib, log channel, dan modul berisiko.",
        "button_based": True,
    },
    "system": {
        "title": "🛠 Sistem",
        "command": "health / restart / update / logs / eval",
        "description": "Pantau runtime userbot, update/restart service, ambil log, dan eksekusi tool owner saat diperlukan.",
        "button_based": False,
    },
    "suggestions": {
        "title": "💡 Saran Fitur",
        "command": "ownersaran",
        "description": "Tampilkan rekomendasi fitur lanjutan untuk owner.",
        "button_based": True,
    },
}

OWNER_FEATURE_IDEAS = [
    "Auto-reminder expired H-7/H-3/H-1 ke customer dan owner.",
    "Tombol approve/reject invoice agar status pembayaran rapi.",
    "Kupon diskon/reseller code untuk tracking performa seller.",
    "Export CSV customer, invoice, dan audit untuk arsip bisnis.",
    "Auto-clean userbot expired agar resource server tetap hemat.",
    "Dashboard risiko: env kosong, modul sensitif aktif, dan user tanpa expired date.",
    "Template broadcast tersimpan untuk promo, maintenance, dan renewal.",
]


def _command_line(prefix, command, description):
    return f"• <code>{prefix}{command}</code> — {description}"


async def _prefix_for_message(message):
    if getattr(message, "command", None) and message.command:
        text = message.text or ""
        command = message.command[0]
        if command in text:
            return text.split(command, 1)[0]
    if getattr(message, "from_user", None):
        prefixes = await ubot.get_prefix(message.from_user.id)
        return prefixes[0] if prefixes else "."
    return "/"


async def _owner_buttons():
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("📋 Menu Owner", callback_data="owner_menu_home"),
                InlineKeyboardButton("💡 Saran Fitur", callback_data="owner_menu_saran"),
            ],
            [
                InlineKeyboardButton("🔐 Security", callback_data="owner_security"),
                InlineKeyboardButton("🧾 Audit", callback_data="owner_audit"),
            ],
        ]
    )


def _owner_menu_buttons():
    rows = []
    feature_buttons = [
        InlineKeyboardButton(data["title"], callback_data=f"owner_feature_{key}")
        for key, data in OWNER_FEATURES.items()
    ]
    for index in range(0, len(feature_buttons), 2):
        rows.append(feature_buttons[index:index + 2])
    return InlineKeyboardMarkup(rows)


def _owner_back_buttons():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Kembali ke Menu Owner", callback_data="owner_menu_home")]]
    )


def _append_owner_back(markup):
    keyboard = []
    if markup and getattr(markup, "inline_keyboard", None):
        keyboard = [list(row) for row in markup.inline_keyboard]
    keyboard.append([InlineKeyboardButton("⬅️ Kembali ke Menu Owner", callback_data="owner_menu_home")])
    return InlineKeyboardMarkup(keyboard)


async def _edit_owner_message(callback_query, text, reply_markup=None):
    message = callback_query.message
    if getattr(message, "photo", None) or getattr(message, "caption", None):
        try:
            return await message.edit_caption(
                caption=text,
                reply_markup=reply_markup,
            )
        except Exception:
            pass
    return await callback_query.edit_message_text(
        text,
        reply_markup=reply_markup,
        disable_web_page_preview=True,
    )


def _render_owner_menu(prefix="."):
    return f"""
<blockquote><b>👑 OWNER COMMAND</b>

Pilih tombol judul fitur khusus owner di bawah ini.
• Fitur berbasis tombol akan dibuka lengkap dengan tombol aksinya.
• Fitur berbasis perintah akan menampilkan keterangan dan format perintah.

<b>Shortcut utama</b>
{_command_line(prefix, "ownerpanel", "Dashboard bisnis dan operasional.")}
{_command_line(prefix, "modebayar", "Atur pembayaran otomatis/manual.")}
{_command_line(prefix, "securitycheck", "Cek konfigurasi sensitif.")}
{_command_line(prefix, "auditlog", "Audit aktivitas owner/admin.")}

<i>Menu ini hanya muncul untuk owner dari pesan /start.</i></blockquote>
"""


def _render_owner_section(section, prefix="."):
    data = OWNER_MENU_SECTIONS.get(section)
    if not data:
        return _render_owner_menu(prefix)
    lines = [_command_line(prefix, command, description) for command, description in data["items"]]
    return f"<blockquote><b>{data['title']}</b>\n\n" + "\n".join(lines) + "</blockquote>"


def _render_owner_suggestions():
    ideas = "\n".join(f"• {idea}" for idea in OWNER_FEATURE_IDEAS)
    return f"<blockquote><b>💡 SARAN FITUR UNTUK OWNER</b>\n\n{ideas}</blockquote>"


async def _ownercmd_command(client, message):
    prefix = await _prefix_for_message(message)
    await add_owner_audit(message.from_user.id, "ownercmd")
    await message.reply_text(_render_owner_menu(prefix), reply_markup=_owner_menu_buttons())


@PY.BOT(["ownercmd", "ownermenu", "ownerhelp"])
@PY.OWNER
async def _(client, message):
    await _ownercmd_command(client, message)


@PY.UBOT("ownercmd|ownermenu|ownerhelp")
@PY.OWNER
async def _(client, message):
    await _ownercmd_command(client, message)


@PY.BOT("ownersaran")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "ownersaran")
    await message.reply_text(_render_owner_suggestions(), reply_markup=_owner_back_buttons())


@PY.UBOT("ownersaran")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "ownersaran")
    await message.reply_text(_render_owner_suggestions(), reply_markup=_owner_back_buttons())


@PY.BOT("ownerpanel")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "ownerpanel")
    await message.reply_text(await _render_owner_panel(), reply_markup=await _owner_buttons())


@PY.UBOT("ownerpanel")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "ownerpanel")
    await message.reply_text(await _render_owner_panel(), reply_markup=await _owner_buttons())


async def _render_security_check():
    missing = get_missing_required_env()
    warnings = []
    if missing:
        warnings.append("Env wajib belum lengkap: " + ", ".join(missing))
    if not os.getenv("RMBG_API"):
        warnings.append("RMBG_API kosong; fitur remove background bisa gagal.")
    if OWNER_ID == 0:
        warnings.append("OWNER_ID masih 0.")
    if not LOGS_MAKER_UBOT:
        warnings.append("LOGS_MAKER_UBOT kosong; log aktivasi tidak akan masuk channel khusus.")

    risky_modules = []
    for module_name in ("eval.py", "updater.py"):
        if os.path.exists(os.path.join("PyroUbot", "modules", module_name)):
            risky_modules.append(module_name)
    if risky_modules:
        warnings.append("Modul sensitif aktif: " + ", ".join(risky_modules))

    status = "✅ Aman dasar" if not warnings else "⚠️ Perlu perhatian"
    body = "\n".join(f"• {item}" for item in warnings) or "• Tidak ada masalah konfigurasi dasar terdeteksi."
    return f"<blockquote><b>🔐 SECURITY CHECK</b>\n\nStatus: <b>{status}</b>\n\n{body}</blockquote>"


@PY.BOT("securitycheck")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "securitycheck")
    await message.reply_text(await _render_security_check())


@PY.UBOT("securitycheck")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "securitycheck")
    await message.reply_text(await _render_security_check())


@PY.CALLBACK("owner_security")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    await _edit_owner_message(callback_query, await _render_security_check(), reply_markup=_owner_back_buttons())


@PY.CALLBACK("owner_panel")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    await _edit_owner_message(callback_query, await _render_owner_panel(), reply_markup=await _owner_buttons())


@PY.CALLBACK("owner_menu_home")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    await _edit_owner_message(callback_query, _render_owner_menu(), reply_markup=_owner_menu_buttons())


@PY.CALLBACK("owner_menu_(customer|billing|broadcast|system)")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    section = callback_query.data.rsplit("_", 1)[-1]
    await _edit_owner_message(callback_query, _render_owner_section(section), reply_markup=_owner_back_buttons())


@PY.CALLBACK("owner_menu_saran")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    await _edit_owner_message(callback_query, _render_owner_suggestions(), reply_markup=_owner_back_buttons())


@PY.CALLBACK("owner_feature_(.*?)")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)

    feature_key = callback_query.data.split("owner_feature_", 1)[-1]
    feature = OWNER_FEATURES.get(feature_key)
    if not feature:
        return await callback_query.answer("Fitur owner tidak ditemukan.", True)

    if feature_key == "ownerpanel":
        return await _edit_owner_message(
            callback_query,
            await _render_owner_panel(),
            reply_markup=_append_owner_back(await _owner_buttons()),
        )

    if feature_key == "paymentmode":
        from PyroUbot.modules.payment import (
            _build_payment_mode_buttons,
            _get_payment_mode,
            _payment_mode_text,
        )

        mode = await _get_payment_mode()
        label, description = _payment_mode_text(mode)
        return await _edit_owner_message(
            callback_query,
            f"""
<blockquote><b>⚙️ Mode Pembayaran Userbot</b>

<b>Status saat ini:</b> {label}
<b>Deskripsi:</b> {description}

<b>Pilih tombol di bawah untuk mengaktifkan pembayaran otomatis Pakasir atau manual QRIS.</b></blockquote>
""",
            reply_markup=_build_payment_mode_buttons(mode, include_owner_back=True),
        )

    if feature_key == "auditlog":
        return await _edit_owner_message(
            callback_query,
            await _render_audit(),
            reply_markup=_owner_back_buttons(),
        )

    if feature_key == "security":
        return await _edit_owner_message(
            callback_query,
            await _render_security_check(),
            reply_markup=_owner_back_buttons(),
        )

    if feature_key == "suggestions":
        return await _edit_owner_message(
            callback_query,
            _render_owner_suggestions(),
            reply_markup=_owner_back_buttons(),
        )

    prefixes = await ubot.get_prefix(callback_query.from_user.id)
    prefix = prefixes[0] if prefixes else "."
    text = f"""
<blockquote><b>{feature['title']}</b>

<b>Perintah:</b> <code>{prefix}{feature['command']}</code>
<b>Tipe:</b> {'Berbasis tombol' if feature['button_based'] else 'Berbasis perintah'}

{feature['description']}

<i>Jalankan perintah di userbot/bot owner sesuai format di atas.</i></blockquote>
"""
    await _edit_owner_message(callback_query, text, reply_markup=_owner_back_buttons())


async def _render_audit(limit=10):
    rows = await get_recent_owner_audits(limit)
    if not rows:
        return "<blockquote><b>🧾 AUDIT LOG</b>\n\nBelum ada audit.</blockquote>"
    lines = []
    for row in rows:
        created = _format_dt(row.get("created_at"))
        target = row.get("target_id") or "-"
        lines.append(f"• {created} | <code>{row.get('actor_id')}</code> | {row.get('action')} | target: <code>{target}</code>")
    return "<blockquote><b>🧾 AUDIT LOG TERBARU</b>\n\n" + "\n".join(lines) + "</blockquote>"


@PY.BOT("auditlog")
@PY.OWNER
async def _(client, message):
    await message.reply_text(await _render_audit())


@PY.UBOT("auditlog")
@PY.OWNER
async def _(client, message):
    await message.reply_text(await _render_audit())


@PY.CALLBACK("owner_audit")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer("Owner only", True)
    await callback_query.edit_message_text(await _render_audit(), reply_markup=_owner_back_buttons())


async def _addowner_command(client, message):
    args = (message.text or "").split(maxsplit=1)
    if len(args) != 2 or not args[1].strip().isdigit():
        return await message.reply_text(
            "Format: <code>/addowner user_id</code>\n"
            "Contoh: <code>/addowner 123456789</code>"
        )

    target_id = int(args[1].strip())
    if target_id <= 0:
        return await message.reply_text("User ID harus berupa angka positif.")

    added = await add_owner_id(target_id, message.from_user.id)
    await add_owner_audit(
        message.from_user.id,
        "owner_added" if added else "owner_already_exists",
        target_id,
        {"target_id": target_id},
    )
    if added:
        return await message.reply_text(
            f"✅ User <code>{target_id}</code> berhasil diangkat menjadi owner.\n"
            "Akses owner langsung aktif dan tetap tersimpan setelah restart."
        )
    await message.reply_text(f"ℹ️ User <code>{target_id}</code> sudah terdaftar sebagai owner.")


async def _getowners_command(client, message):
    owner_ids = sorted(set(OWNER_IDS))
    lines = ["<blockquote><b>👑 DAFTAR OWNER</b>", ""]
    lines.extend(f"• <code>{user_id}</code>" for user_id in owner_ids)
    lines.append(f"\nTotal: <b>{len(owner_ids)}</b></blockquote>")
    await message.reply_text("\n".join(lines))


@PY.BOT("addowner")
@PY.UBOT("addowner")
@PY.OWNER
async def _(client, message):
    await _addowner_command(client, message)


@PY.BOT("getowners")
@PY.UBOT("getowners")
@PY.OWNER
async def _(client, message):
    await _getowners_command(client, message)


async def _customer_text(client, raw_user):
    label, user_id = await _safe_user_label(client, raw_user)
    prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")
    trial_users = await get_list_from_vars(bot.me.id, "TRIAL_USERS")
    seller_users = await get_list_from_vars(bot.me.id, "SELER_USERS")
    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")
    exp = await get_expired_date(user_id)
    prefix = await ubot.get_prefix(user_id)
    if user_id in ultra_users:
        plan = "Ultra Premium"
    elif user_id in prem_users:
        plan = "Premium"
    elif user_id in trial_users:
        plan = "Trial"
    else:
        plan = "None"
    roles = []
    if is_owner(user_id):
        roles.append("owner")
    if user_id in admin_users:
        roles.append("admin")
    if user_id in seller_users:
        roles.append("seller")
    active = "ya" if user_id in ubot._get_my_id else "tidak"
    return f"""
<blockquote><b>👤 CUSTOMER PROFILE</b>

Nama: <b>{label}</b>
ID: <code>{user_id}</code>
Plan: <b>{plan}</b>
Role: <code>{', '.join(roles) if roles else '-'}</code>
Userbot aktif: <b>{active}</b>
Prefix: <code>{' '.join(prefix)}</code>
Expired: <code>{_format_dt(exp)}</code></blockquote>
"""


async def _customer_command(client, message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2 and not message.reply_to_message:
        return await message.reply_text("Format: <code>customer user_id/username</code>")
    raw_user = args[1] if len(args) > 1 else message.reply_to_message.from_user.id
    await add_owner_audit(message.from_user.id, "customer", detail={"query": str(raw_user)})
    try:
        text = await _customer_text(client, raw_user)
    except Exception as error:
        return await message.reply_text(f"User tidak ditemukan: <code>{error}</code>")
    await message.reply_text(text)


@PY.BOT("customer")
@PY.OWNER
async def _(client, message):
    await _customer_command(client, message)


@PY.UBOT("customer")
@PY.OWNER
async def _(client, message):
    await _customer_command(client, message)


async def _invoice_command(client, message):
    args = message.text.split(maxsplit=4)
    if len(args) < 3:
        return await message.reply_text("Format: <code>invoice user_id/username premium|ultra [bulan] [nominal]</code>")
    tier = args[2].lower()
    if tier not in {"premium", "ultra"}:
        return await message.reply_text("Tier harus <code>premium</code> atau <code>ultra</code>.")
    months = int(args[3]) if len(args) >= 4 and args[3].isdigit() else 1
    default_price = 25 if tier == "ultra" else 20
    amount = int(args[4]) if len(args) >= 5 and args[4].isdigit() else default_price * months
    try:
        target = await client.get_users(args[1])
    except Exception as error:
        return await message.reply_text(str(error))
    invoice_id = await create_owner_invoice(target.id, tier, months, amount, message.from_user.id)
    await add_owner_audit(
        message.from_user.id,
        "invoice_created",
        target.id,
        {"invoice_id": invoice_id, "tier": tier, "months": months, "amount": amount},
    )
    buttons = [[InlineKeyboardButton("👤 Profil", callback_data=f"profil {target.id}")]]
    await message.reply_text(
        f"<blockquote><b>🧾 INVOICE DIBUAT</b>\n\nID: <code>{invoice_id}</code>\nUser: <a href=tg://user?id={target.id}>{target.first_name}</a>\nTier: <b>{tier}</b>\nDurasi: <b>{months} bulan</b>\nNominal: <code>{amount}</code>\nStatus: <b>pending</b></blockquote>",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.BOT("invoice")
@PY.OWNER
async def _(client, message):
    await _invoice_command(client, message)


@PY.UBOT("invoice")
@PY.OWNER
async def _(client, message):
    await _invoice_command(client, message)


async def _health_text():
    total = len(ubot._ubot)
    lines = []
    for index, active_client in enumerate(ubot._ubot[:20], start=1):
        exp = await get_expired_date(active_client.me.id)
        lines.append(f"{index}. <code>{active_client.me.id}</code> | {active_client.me.first_name} | exp: <code>{_format_dt(exp)}</code>")
    if total > 20:
        lines.append(f"...dan {total - 20} userbot lainnya")
    body = "\n".join(lines) or "Tidak ada userbot aktif di runtime."
    return f"<blockquote><b>🤖 HEALTH USERBOT</b>\n\nTotal aktif: <code>{total}</code>\n\n{body}</blockquote>"


@PY.BOT("health")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "health")
    await message.reply_text(await _health_text())


@PY.UBOT("health")
@PY.OWNER
async def _(client, message):
    await add_owner_audit(message.from_user.id, "health")
    await message.reply_text(await _health_text())


async def _segment_ids(segment):
    segment = segment.lower()
    if segment == "all":
        ids = set(await get_list_from_vars(bot.me.id, "SAVED_USERS"))
        ids.update(int(active_client.me.id) for active_client in ubot._ubot)
        return list(ids)
    if segment == "premium":
        return await get_list_from_vars(bot.me.id, "PREM_USERS")
    if segment == "ultra":
        return await get_list_from_vars(bot.me.id, "ULTRA_PREM")
    if segment == "trial":
        return await get_list_from_vars(bot.me.id, "TRIAL_USERS")
    if segment == "expired":
        ids = set(await get_list_from_vars(bot.me.id, "PREM_USERS"))
        ids.update(await get_list_from_vars(bot.me.id, "ULTRA_PREM"))
        ids.update(await get_list_from_vars(bot.me.id, "TRIAL_USERS"))
        expired = []
        for user_id in ids:
            exp = await get_expired_date(int(user_id))
            if not exp or exp <= _now_for(exp):
                expired.append(int(user_id))
        return expired
    return []


async def _obc_command(client, message):
    args = message.text.split(maxsplit=2)
    if len(args) < 2:
        return await message.reply_text("Format: <code>obc all|premium|ultra|trial|expired teks</code> atau reply pesan.")
    segment = args[1].lower()
    target_ids = await _segment_ids(segment)
    if not target_ids:
        return await message.reply_text("Target segment kosong atau segment tidak dikenal.")
    if not message.reply_to_message and len(args) < 3:
        return await message.reply_text("Balas pesan atau isi teks broadcast.")

    status = await message.reply_text(f"Mengirim broadcast ke {len(target_ids)} target segment <b>{segment}</b>...")
    done = 0
    failed = 0
    for user_id in target_ids:
        try:
            if message.reply_to_message:
                await message.reply_to_message.copy(int(user_id))
            else:
                await bot.send_message(int(user_id), args[2])
            done += 1
        except Exception:
            failed += 1
    await add_owner_audit(
        message.from_user.id,
        "broadcast_segment",
        detail={"segment": segment, "target": len(target_ids), "done": done, "failed": failed},
    )
    await status.edit(f"✅ Broadcast selesai\nSegment: <b>{segment}</b>\nSukses: <code>{done}</code>\nGagal: <code>{failed}</code>")


@PY.BOT("obc")
@PY.OWNER
async def _(client, message):
    await _obc_command(client, message)


@PY.UBOT("obc")
@PY.OWNER
async def _(client, message):
    await _obc_command(client, message)
