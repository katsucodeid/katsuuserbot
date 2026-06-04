import asyncio
import secrets
from io import BytesIO
from datetime import datetime
from urllib.parse import urlencode

from aiohttp import ClientSession
import qrcode
from dateutil.relativedelta import relativedelta
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pytz import timezone as pytz_timezone

from PyroUbot import *
from PyroUbot.config import (
    PAKASIR_API_KEY,
    PAKASIR_PAYMENT_METHOD,
    PAKASIR_POLL_INTERVAL,
    PAKASIR_SLUG,
)

CONFIRM_PAYMENT = []
PAYMENT_TIER = {}
PAYMENT_MONTH = {}
PAKASIR_CHECKER_TASK = None

PAKASIR_BASE_URL = "https://app.pakasir.com"
MANUAL_QRIS_IMAGE = "https://files.catbox.moe/ww1z9z.jpg"
PAYMENT_MODE_VAR = "PAYMENT_MODE"
PAYMENT_MODE_AUTO = "auto"
PAYMENT_MODE_MANUAL = "manual"
PACKAGE_PRICE = {
    "premium": 20000,
    "ultra": 25000,
    "upgrade": 5000,
}
PACKAGE_LABEL = {
    "premium": "Premium",
    "ultra": "Ultra Premium",
    "upgrade": "Upgrade Premium ke Ultra Premium",
}


async def _edit_payment_message(callback_query, text):
    """Edit hasil konfirmasi pada pesan owner, termasuk pesan bukti transfer berupa foto."""
    message = callback_query.message
    try:
        if getattr(message, "photo", None) or getattr(message, "caption", None):
            return await message.edit_caption(text, reply_markup=None)
        return await callback_query.edit_message_text(text)
    except Exception:
        try:
            await message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        return await message.reply_text(text)


def _is_pakasir_ready():
    return bool(PAKASIR_SLUG and PAKASIR_API_KEY)


async def _get_payment_mode():
    mode = await get_vars(bot.me.id, PAYMENT_MODE_VAR)
    return PAYMENT_MODE_MANUAL if mode == PAYMENT_MODE_MANUAL else PAYMENT_MODE_AUTO


async def _is_auto_payment_enabled():
    return await _get_payment_mode() == PAYMENT_MODE_AUTO


def _payment_mode_text(mode: str):
    if mode == PAYMENT_MODE_MANUAL:
        return (
            "Manual QRIS",
            "Pembayaran manual aktif. User wajib scan QRIS manual dan mengirim bukti transaksi ke owner.",
        )
    return (
        "Otomatis Pakasir",
        "Pembayaran otomatis aktif. User scan QR Pakasir, lalu status aktif otomatis tanpa kirim bukti transaksi.",
    )


def _build_payment_mode_buttons(mode: str, include_owner_back: bool = False):
    auto_prefix = "✅ " if mode == PAYMENT_MODE_AUTO else ""
    manual_prefix = "✅ " if mode == PAYMENT_MODE_MANUAL else ""
    keyboard = [
        [
            InlineKeyboardButton(
                f"{auto_prefix}Otomatis Pakasir",
                callback_data=f"payment_mode {PAYMENT_MODE_AUTO}",
            )
        ],
        [
            InlineKeyboardButton(
                f"{manual_prefix}Manual QRIS",
                callback_data=f"payment_mode {PAYMENT_MODE_MANUAL}",
            )
        ],
    ]
    if include_owner_back:
        keyboard.append([InlineKeyboardButton("⬅️ Kembali ke Menu Owner", callback_data="owner_menu_home")])
    return InlineKeyboardMarkup(keyboard)


def _build_qr_image(qr_data: str, order_id: str):
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_data)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.name = f"pakasir_{order_id}.png"
    buffer.seek(0)
    return buffer


def _build_payment_url(order_id: str, amount: int):
    query = urlencode({"order_id": order_id, "qris_only": "1"})
    return f"{PAKASIR_BASE_URL}/pay/{PAKASIR_SLUG}/{amount}?{query}"


def _new_order_id(user_id: int, tier: str):
    return f"NOVUS-{tier.upper()}-{user_id}-{datetime.now().strftime('%y%m%d%H%M%S')}-{secrets.token_hex(3).upper()}"


def _normalise_tier(tier: str):
    if tier in {"ultra", "upgrade"}:
        return tier
    return "premium"


def _amount_for(tier: str, months: int):
    return PACKAGE_PRICE[_normalise_tier(tier)] * months


async def _request_json(method: str, url: str, **kwargs):
    session = aiosession
    close_session = False
    if session is None:
        session = ClientSession()
        close_session = True
    try:
        async with session.request(method, url, **kwargs) as response:
            data = await response.json(content_type=None)
            if response.status >= 400:
                raise RuntimeError(data)
            return data
    finally:
        if close_session:
            await session.close()


async def _create_pakasir_transaction(order_id: str, amount: int):
    payload = {
        "project": PAKASIR_SLUG,
        "order_id": order_id,
        "amount": amount,
        "api_key": PAKASIR_API_KEY,
    }
    url = f"{PAKASIR_BASE_URL}/api/transactioncreate/{PAKASIR_PAYMENT_METHOD}"
    return await _request_json("POST", url, json=payload)


async def _get_pakasir_transaction(order_id: str, amount: int):
    params = {
        "project": PAKASIR_SLUG,
        "amount": amount,
        "order_id": order_id,
        "api_key": PAKASIR_API_KEY,
    }
    return await _request_json("GET", f"{PAKASIR_BASE_URL}/api/transactiondetail", params=params)


async def _grant_paid_order(client, order, detail=None):
    if order.get("status") == "paid":
        return False

    user_id = int(order["user_id"])
    tier = _normalise_tier(order.get("tier", "premium"))
    months = int(order.get("months", 1))
    now = datetime.now(pytz_timezone("Asia/Jakarta"))
    expired = now + relativedelta(months=months)
    await set_expired_date(user_id, expired)

    premium_users = await get_list_from_vars(client.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(client.me.id, "ULTRA_PREM") or []
    if tier in {"ultra", "upgrade"}:
        if user_id not in ultra_users:
            await add_to_vars(client.me.id, "ULTRA_PREM", user_id)
        await remove_from_vars(client.me.id, "PREM_USERS", user_id)
        granted_tier = "ultra"
    else:
        if user_id not in premium_users:
            await add_to_vars(client.me.id, "PREM_USERS", user_id)
        await remove_from_vars(client.me.id, "ULTRA_PREM", user_id)
        granted_tier = "premium"

    invoice_id = await create_owner_invoice(
        user_id,
        granted_tier,
        months,
        int(order.get("amount", 0)),
        OWNER_ID,
        status="paid",
    )
    await add_owner_audit(
        OWNER_ID,
        "pakasir_payment_paid",
        user_id,
        {
            "tier": tier,
            "months": months,
            "invoice_id": invoice_id,
            "order_id": order["order_id"],
            "detail": detail or {},
        },
    )
    await mark_pakasir_order_paid(order["order_id"], detail or {})

    buttons = [[InlineKeyboardButton("🔥 ʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ 🔥", callback_data="buat_ubot")]]
    try:
        await bot.send_message(
            user_id,
            f"""
<blockquote><b>✅ Pembayaran Pakasir berhasil!</b>

<b>Order ID:</b> <code>{order['order_id']}</code>
<b>Paket:</b> {PACKAGE_LABEL[tier]}
<b>Durasi:</b> {months} bulan
<b>Expired:</b> {expired.strftime('%d-%m-%Y')}

<b>Status kamu sudah otomatis aktif. Silakan klik tombol di bawah untuk membuat userbot.</b></blockquote>
""",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception:
        pass

    try:
        await bot.send_message(
            OWNER_ID,
            f"""
<b>✅ Pakasir payment paid</b>
<b>Order ID:</b> <code>{order['order_id']}</code>
<b>User ID:</b> <code>{user_id}</code>
<b>Paket:</b> {PACKAGE_LABEL[tier]}
<b>Durasi:</b> {months} bulan
<b>Amount:</b> Rp{int(order.get('amount', 0)):,}
""".replace(",", "."),
        )
    except Exception:
        pass

    PAYMENT_TIER.pop(user_id, None)
    PAYMENT_MONTH.pop(user_id, None)
    return True


async def _check_single_order(client, order):
    detail = await _get_pakasir_transaction(order["order_id"], int(order["amount"]))
    transaction = detail.get("transaction") or {}
    status = str(transaction.get("status", "")).lower()
    if status == "completed":
        await _grant_paid_order(client, order, transaction)
        return "paid"
    if status in {"cancelled", "canceled", "failed", "expired"}:
        await mark_pakasir_order_failed(order["order_id"], status, transaction)
        return status
    return status or "pending"


async def _pakasir_checker_loop(client):
    await asyncio.sleep(5)
    while True:
        try:
            if _is_pakasir_ready():
                for order in await get_pending_pakasir_orders():
                    try:
                        await _check_single_order(client, order)
                    except Exception as error:
                        print(f"[PAKASIR] gagal cek {order.get('order_id')}: {error}")
        except asyncio.CancelledError:
            raise
        except Exception as error:
            print(f"[PAKASIR] checker error: {error}")
        await asyncio.sleep(max(PAKASIR_POLL_INTERVAL, 10))


async def _ensure_pakasir_checker(client):
    global PAKASIR_CHECKER_TASK
    if PAKASIR_CHECKER_TASK is None or PAKASIR_CHECKER_TASK.done():
        PAKASIR_CHECKER_TASK = asyncio.create_task(_pakasir_checker_loop(client))


async def _send_pakasir_invoice(client, user_id: int, tier: str, months: int):
    tier = _normalise_tier(tier)
    amount = _amount_for(tier, months)
    order_id = _new_order_id(user_id, tier)
    payment_url = _build_payment_url(order_id, amount)
    payment_number = None
    total_payment = amount
    expired_at = None

    try:
        result = await _create_pakasir_transaction(order_id, amount)
        payment = result.get("payment") or {}
        payment_number = payment.get("payment_number")
        total_payment = int(payment.get("total_payment") or amount)
        expired_at = payment.get("expired_at")
    except Exception as error:
        await bot.send_message(
            OWNER_ID,
            f"⚠️ Gagal membuat transaksi API Pakasir untuk <code>{order_id}</code>. Menggunakan link pembayaran biasa. Error: <code>{error}</code>",
        )

    order = await create_pakasir_order(
        order_id=order_id,
        user_id=user_id,
        tier=tier,
        months=months,
        amount=amount,
        payment_url=payment_url,
        payment_method=PAKASIR_PAYMENT_METHOD,
        payment_number=payment_number,
        total_payment=total_payment,
        expired_at=expired_at,
    )
    await add_owner_audit(
        user_id,
        "pakasir_payment_created",
        user_id,
        {"tier": tier, "months": months, "order_id": order_id, "amount": amount},
    )
    await _ensure_pakasir_checker(client)

    buttons = [
        [InlineKeyboardButton("✅ Cek Pembayaran", callback_data=f"pakasir_check {order_id}")],
        [InlineKeyboardButton("❌ Batal", callback_data=f"pakasir_cancel {order_id}")],
    ]
    if not payment_number:
        buttons.insert(0, [InlineKeyboardButton("💳 Bayar via Pakasir", url=payment_url)])

    caption = f"""
<blockquote><b>🧾 Invoice Pakasir otomatis</b>

<b>Order ID:</b> <code>{order_id}</code>
<b>Paket:</b> {PACKAGE_LABEL[tier]}
<b>Durasi:</b> {months} bulan
<b>Nominal Produk:</b> Rp{amount:,}
<b>Total Bayar:</b> Rp{total_payment:,}
<b>Expired Payment:</b> {expired_at or '-'}

<b>Scan QR Pakasir di atas untuk membayar. Setelah membayar, tekan tombol Cek Pembayaran agar status Premium/Ultra aktif otomatis dan tombol buat userbot muncul.</b></blockquote>
""".replace(",", ".")

    if payment_number:
        qr_image = _build_qr_image(payment_number, order_id)
        await bot.send_photo(
            user_id,
            photo=qr_image,
            caption=caption,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    else:
        await bot.send_message(
            user_id,
            caption + "\n<b>QR Pakasir belum tersedia dari API. Silakan gunakan tombol Bayar via Pakasir.</b>",
            reply_markup=InlineKeyboardMarkup(buttons),
            disable_web_page_preview=True,
        )
    return order


async def _send_manual_payment_invoice(user_id: int, tier: str, months: int):
    tier = _normalise_tier(tier)
    amount = _amount_for(tier, months)
    if user_id not in CONFIRM_PAYMENT:
        CONFIRM_PAYMENT.append(user_id)

    caption = f"""
<blockquote><b>🧾 Invoice pembayaran manual</b>

<b>Paket:</b> {PACKAGE_LABEL[tier]}
<b>Durasi:</b> {months} bulan
<b>Total Bayar:</b> Rp{amount:,}

<b>Scan QRIS di atas untuk membayar, lalu kirim foto/screenshot bukti transaksi di chat ini. Bukti pembayaran akan diteruskan ke owner untuk dicek manual.</b></blockquote>
""".replace(",", ".")
    await bot.send_photo(user_id, photo=MANUAL_QRIS_IMAGE, caption=caption)


@PY.CALLBACK("^(confirm|ultra_confirm|upgrade_confirm)")
async def _(client, callback_query):
    user_id = int(callback_query.from_user.id)
    if callback_query.data.startswith("ultra_"):
        PAYMENT_TIER[user_id] = "ultra"
    elif callback_query.data.startswith("upgrade_"):
        PAYMENT_TIER[user_id] = "upgrade"
    tier = _normalise_tier(PAYMENT_TIER.get(user_id, "premium"))
    months = int(PAYMENT_MONTH.get(user_id, 1))

    if await _is_auto_payment_enabled():
        if not _is_pakasir_ready():
            return await callback_query.answer("Konfigurasi Pakasir belum lengkap.", show_alert=True)
        await callback_query.message.delete()
        await _send_pakasir_invoice(client, user_id, tier, months)
        return

    await callback_query.message.delete()
    await _send_manual_payment_invoice(user_id, tier, months)


@PY.CALLBACK("^(kurang|tambah)")
async def _(client, callback_query):
    data = callback_query.data.split()
    if len(data) < 2 or not data[1].isdigit():
        return await callback_query.answer("Data bulan tidak valid.", show_alert=True)

    bulan = int(data[1])
    query = data[0]
    if query == "kurang" and bulan > 1:
        bulan -= 1
    elif query == "tambah" and bulan < 12:
        bulan += 1

    PAYMENT_TIER[callback_query.from_user.id] = "premium"
    PAYMENT_MONTH[callback_query.from_user.id] = bulan
    total_harga = PACKAGE_PRICE["premium"] * bulan // 1000
    buttons = BTN.PLUS_MINUS(bulan, callback_query.from_user.id)
    mode = await _get_payment_mode()
    _, mode_description = _payment_mode_text(mode)
    await callback_query.message.edit_text(
        await MSG.TEXT_PAYMENT(20, total_harga, bulan)
        + f"\n\n<b>✅ {mode_description}</b>",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("^(ultra_kurang|ultra_tambah|upgrade_kurang|upgrade_tambah)")
async def _(client, callback_query):
    data = callback_query.data.split()
    if len(data) < 2 or not data[1].isdigit():
        return await callback_query.answer("Data bulan tidak valid.", show_alert=True)

    bulan = int(data[1])
    query = data[0]
    is_upgrade = query.startswith("upgrade_")
    if query in {"ultra_kurang", "upgrade_kurang"} and bulan > 1:
        bulan -= 1
    elif query in {"ultra_tambah", "upgrade_tambah"} and bulan < 12:
        bulan += 1

    tier = "upgrade" if is_upgrade else "ultra"
    harga = PACKAGE_PRICE[tier] // 1000
    PAYMENT_TIER[callback_query.from_user.id] = tier
    PAYMENT_MONTH[callback_query.from_user.id] = bulan
    total_harga = PACKAGE_PRICE[tier] * bulan // 1000
    buttons = BTN.PLUS_MINUS(
        bulan,
        callback_query.from_user.id,
        callback_prefix="upgrade_" if is_upgrade else "ultra_",
    )
    label = "🚀 Upgrade Premium ke Ultra Premium" if is_upgrade else "🚀 Paket Ultra Premium"
    mode = await _get_payment_mode()
    _, mode_description = _payment_mode_text(mode)
    await callback_query.message.edit_text(
        await MSG.TEXT_PAYMENT(harga, total_harga, bulan)
        + f"\n\n<b>{label} aktif. {mode_description}</b>",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("^(pakasir_check|pakasir_cancel)")
async def _(client, callback_query):
    data = callback_query.data.split(maxsplit=1)
    if len(data) < 2:
        return await callback_query.answer("Order ID tidak ditemukan.", show_alert=True)

    action, order_id = data
    order = await get_pakasir_order(order_id)
    if not order:
        return await callback_query.answer("Invoice tidak ditemukan.", show_alert=True)
    if callback_query.from_user.id not in {int(order["user_id"]), OWNER_ID}:
        return await callback_query.answer("Invoice ini bukan milik Anda.", show_alert=True)

    if action == "pakasir_cancel":
        if order.get("status") == "paid":
            return await callback_query.answer("Invoice sudah paid dan tidak bisa dibatalkan.", show_alert=True)
        await mark_pakasir_order_failed(order_id, "cancelled", {"cancelled_by": callback_query.from_user.id})
        await callback_query.message.edit_text(f"❌ Invoice <code>{order_id}</code> dibatalkan.")
        return

    if order.get("status") == "paid":
        return await callback_query.answer("Invoice sudah dibayar dan akses sudah aktif.", show_alert=True)

    await callback_query.answer("Sedang mengecek pembayaran ke Pakasir...")
    status = await _check_single_order(client, order)
    if status == "paid":
        await callback_query.message.edit_text(
            f"✅ Pembayaran <code>{order_id}</code> berhasil. Status akun sudah otomatis aktif."
        )
    else:
        await callback_query.answer(f"Status pembayaran saat ini: {status}", show_alert=True)


@PY.BOT("buy|beli|upgradeultra")
@PY.PRIVATE
async def _(client, message):
    args = message.text.split()
    if len(args) < 2:
        return await message.reply_text(
            "Format:\n"
            "/buy premium [bulan]\n"
            "/buy ultra [bulan]\n"
            "/upgradeultra [bulan]"
        )

    command = args[0].lstrip("/").lower()
    tier = "upgrade" if command == "upgradeultra" else args[1].lower()
    if tier not in {"premium", "ultra", "upgrade"}:
        return await message.reply_text("Paket harus premium, ultra, atau upgrade.")

    months_arg_index = 1 if command == "upgradeultra" else 2
    months = 1
    if len(args) > months_arg_index:
        if not args[months_arg_index].isdigit():
            return await message.reply_text("Durasi bulan harus angka.")
        months = int(args[months_arg_index])
    if months < 1 or months > 12:
        return await message.reply_text("Durasi hanya 1 sampai 12 bulan.")

    PAYMENT_TIER[message.from_user.id] = tier
    PAYMENT_MONTH[message.from_user.id] = months
    if await _is_auto_payment_enabled():
        if not _is_pakasir_ready():
            return await message.reply_text("Konfigurasi Pakasir belum lengkap.")
        await _ensure_pakasir_checker(client)
        await _send_pakasir_invoice(client, message.from_user.id, tier, months)
    else:
        await _send_manual_payment_invoice(message.from_user.id, tier, months)


@PY.BOT("paymentmode|modebayar")
@PY.OWNER
async def _(client, message):
    mode = await _get_payment_mode()
    label, description = _payment_mode_text(mode)
    await message.reply_text(
        f"""
<blockquote><b>⚙️ Mode Pembayaran Userbot</b>

<b>Status saat ini:</b> {label}
<b>Deskripsi:</b> {description}

<b>Pilih tombol di bawah untuk mengaktifkan/menonaktifkan pembayaran otomatis atau manual.</b></blockquote>
""",
        reply_markup=_build_payment_mode_buttons(mode),
    )


@PY.CALLBACK("^payment_mode")
async def _(client, callback_query):
    if callback_query.from_user.id != OWNER_ID:
        return await callback_query.answer("Hanya owner yang dapat mengubah mode pembayaran.", show_alert=True)

    data = callback_query.data.split(maxsplit=1)
    if len(data) < 2 or data[1] not in {PAYMENT_MODE_AUTO, PAYMENT_MODE_MANUAL}:
        return await callback_query.answer("Mode pembayaran tidak valid.", show_alert=True)

    mode = data[1]
    await set_vars(bot.me.id, PAYMENT_MODE_VAR, mode)
    label, description = _payment_mode_text(mode)
    await add_owner_audit(
        callback_query.from_user.id,
        "payment_mode_changed",
        callback_query.from_user.id,
        {"mode": mode},
    )
    include_owner_back = any(
        getattr(button, "callback_data", None) == "owner_menu_home"
        for row in getattr(callback_query.message.reply_markup, "inline_keyboard", [])
        for button in row
    )
    updated_text = f"""
<blockquote><b>✅ Mode pembayaran diperbarui</b>

<b>Status sekarang:</b> {label}
<b>Deskripsi:</b> {description}</blockquote>
"""
    updated_markup = _build_payment_mode_buttons(mode, include_owner_back=include_owner_back)
    if getattr(callback_query.message, "photo", None) or getattr(callback_query.message, "caption", None):
        await callback_query.message.edit_caption(updated_text, reply_markup=updated_markup)
    else:
        await callback_query.message.edit_text(updated_text, reply_markup=updated_markup)
    await callback_query.answer(f"Mode pembayaran: {label}")


@bot.on_message(filters.private & (filters.photo | filters.document), group=0)
async def _(client, message):
    user_id = message.from_user.id if message.from_user else 0
    if user_id not in CONFIRM_PAYMENT:
        return

    mode = await _get_payment_mode()
    if mode != PAYMENT_MODE_MANUAL:
        CONFIRM_PAYMENT.remove(user_id)
        return

    tier = _normalise_tier(PAYMENT_TIER.get(user_id, "premium"))
    months = int(PAYMENT_MONTH.get(user_id, 1))
    amount = _amount_for(tier, months)
    payment_tier = "ultra" if tier in {"ultra", "upgrade"} else "premium"
    user_name = f"{message.from_user.first_name or ''} {message.from_user.last_name or ''}".strip()
    caption = f"""
<blockquote><b>📥 Bukti pembayaran manual masuk</b>

<b>User:</b> <a href=tg://user?id={user_id}>{user_name or user_id}</a>
<b>User ID:</b> <code>{user_id}</code>
<b>Paket:</b> {PACKAGE_LABEL[tier]}
<b>Durasi:</b> {months} bulan
<b>Nominal:</b> Rp{amount:,}

<b>Pilih durasi pada tombol untuk menyetujui, atau tolak pembayaran.</b></blockquote>
""".replace(",", ".")
    buttons = BTN.ADD_EXP(user_id, payment_tier=payment_tier)

    try:
        if message.photo:
            await bot.send_photo(OWNER_ID, message.photo.file_id, caption=caption, reply_markup=buttons)
        else:
            await bot.send_document(OWNER_ID, message.document.file_id, caption=caption, reply_markup=buttons)
    except Exception as error:
        return await message.reply_text(f"❌ Gagal mengirim bukti ke owner: <code>{error}</code>")

    CONFIRM_PAYMENT.remove(user_id)
    await message.reply_text(
        "✅ Bukti pembayaran sudah dikirim ke owner. Mohon tunggu konfirmasi manual."
    )


@PY.BOT("pakasirpending")
@PY.OWNER
async def _(client, message):
    await _ensure_pakasir_checker(client)
    orders = await get_pending_pakasir_orders(limit=10)
    if not orders:
        return await message.reply_text("Tidak ada invoice Pakasir pending.")
    lines = ["<b>Invoice Pakasir pending:</b>"]
    for order in orders:
        lines.append(
            f"• <code>{order['order_id']}</code> | <code>{order['user_id']}</code> | {order['tier']} | Rp{int(order['amount']):,}".replace(",", ".")
        )
    await message.reply_text("\n".join(lines))


@PY.BOT("pakasirsim")
@PY.OWNER
async def _(client, message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        return await message.reply_text("Format: /pakasirsim ORDER_ID")
    order = await get_pakasir_order(args[1])
    if not order:
        return await message.reply_text("Invoice tidak ditemukan.")
    payload = {
        "project": PAKASIR_SLUG,
        "order_id": order["order_id"],
        "amount": int(order["amount"]),
        "api_key": PAKASIR_API_KEY,
    }
    result = await _request_json("POST", f"{PAKASIR_BASE_URL}/api/paymentsimulation", json=payload)
    await message.reply_text(f"Simulasi dikirim. Response: <code>{result}</code>")


@PY.CALLBACK("^(success|success_ultra|failed|home)")
async def _(client, callback_query):
    query = callback_query.data.split()
    if len(query) < 2:
        return await callback_query.answer("Data tombol tidak lengkap.", show_alert=True)

    action = query[0]
    try:
        get_user = await bot.get_users(int(query[1]))
    except Exception as error:
        return await callback_query.answer(f"User tidak ditemukan: {error}", show_alert=True)

    if action in {"success", "success_ultra", "failed"} and callback_query.from_user.id != OWNER_ID:
        return await callback_query.answer("Hanya owner yang dapat memproses pembayaran.", show_alert=True)

    if action in {"success", "success_ultra", "failed"}:
        await callback_query.answer("Memproses pembayaran...")

    if action in {"success", "success_ultra"}:
        if len(query) < 3:
            return await callback_query.answer("Data bulan tidak lengkap.", show_alert=True)
        try:
            months = int(query[2])
            if months < 1:
                raise ValueError
        except (TypeError, ValueError):
            return await callback_query.answer("Data bulan tidak valid.", show_alert=True)

        is_ultra = action == "success_ultra"
        selected_tier = _normalise_tier(PAYMENT_TIER.get(get_user.id, "ultra" if is_ultra else "premium"))
        invoice_tier = "ultra" if selected_tier in {"ultra", "upgrade"} else "premium"
        invoice_amount = _amount_for(selected_tier, months)
        buttons = [[InlineKeyboardButton("🔥 ʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ 🔥", callback_data="buat_ubot")]]
        try:
            if is_ultra:
                await bot.send_message(
                    get_user.id,
                    "⚡️ <b>Pembelian/Peningkatan Ultra Premium Berhasil</b>\n\n"
                    f"Akun kamu sekarang menjadi Ultra Premium dengan durasi: <b>{months} bulan</b>.",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
            else:
                await bot.send_message(
                    get_user.id,
                    """
<blockquote><b>✅ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ ʙᴇʀʜᴀsɪʟ ᴅɪᴋᴏɴꜰɪʀᴍᴀsɪ</b>

<b>💬 sᴇᴋᴀʀᴀɴɢ ᴀɴᴅᴀ ʙɪsᴀ ᴍᴇᴍʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ</b></blockquote>
""",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
        except Exception:
            pass

        now = datetime.now(pytz_timezone("Asia/Jakarta"))
        expired = now + relativedelta(months=months)
        await set_expired_date(get_user.id, expired)

        if is_ultra:
            await add_to_vars(client.me.id, "ULTRA_PREM", get_user.id)
            await remove_from_vars(client.me.id, "PREM_USERS", get_user.id)
            invoice_id = await create_owner_invoice(
                get_user.id,
                invoice_tier,
                months,
                invoice_amount,
                callback_query.from_user.id,
                status="paid",
            )
            await add_owner_audit(
                callback_query.from_user.id,
                "payment_approved",
                get_user.id,
                {"tier": selected_tier, "months": months, "invoice_id": invoice_id},
            )
            PAYMENT_TIER.pop(get_user.id, None)
            PAYMENT_MONTH.pop(get_user.id, None)
            return await _edit_payment_message(
                callback_query,
                f"✅ {get_user.first_name} {get_user.last_name or ''} dikonfirmasi menjadi ULTRA PREMIUM selama {months} bulan.",
            )

        await add_to_vars(client.me.id, "PREM_USERS", get_user.id)
        await remove_from_vars(client.me.id, "ULTRA_PREM", get_user.id)
        invoice_id = await create_owner_invoice(
            get_user.id,
            invoice_tier,
            months,
            invoice_amount,
            callback_query.from_user.id,
            status="paid",
        )
        await add_owner_audit(
            callback_query.from_user.id,
            "payment_approved",
            get_user.id,
            {"tier": selected_tier, "months": months, "invoice_id": invoice_id},
        )
        PAYMENT_TIER.pop(get_user.id, None)
        PAYMENT_MONTH.pop(get_user.id, None)
        return await _edit_payment_message(
            callback_query,
            f"""
<blockquote><b>✅ {get_user.first_name} {get_user.last_name or ''} ᴅɪᴛᴀᴍʙᴀʜᴋᴀɴ ᴋᴇ ᴀɴɢɢᴏᴛᴀ ᴘʀᴇᴍɪᴜᴍ selama {months} bulan</b></blockquote>
""",
        )

    if action == "failed":
        buttons = [[InlineKeyboardButton("💳 ʟᴀᴋᴜᴋᴀɴ ᴘᴇᴍʙᴀʏᴀʀᴀɴ 💳", callback_data="bayar_dulu")]]
        try:
            await bot.send_message(
                get_user.id,
                """
<b>❌ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ ᴛɪᴅᴀᴋ ʙɪsᴀ ᴅɪᴋᴏɴꜰɪʀᴍᴀsɪ</b>

<b>💬 sɪʟᴀʜᴋᴀɴ ʟᴀᴋᴜᴋᴀɴ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴅᴇɴɢᴀɴ ʙᴇɴᴀʀ</b>
""",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        except Exception:
            pass
        tier = PAYMENT_TIER.get(get_user.id, "premium")
        months = PAYMENT_MONTH.get(get_user.id, 1)
        invoice_id = await create_owner_invoice(
            get_user.id,
            tier,
            months,
            0,
            callback_query.from_user.id,
            status="rejected",
        )
        await add_owner_audit(
            callback_query.from_user.id,
            "payment_rejected",
            get_user.id,
            {"tier": tier, "months": months, "invoice_id": invoice_id},
        )
        PAYMENT_TIER.pop(get_user.id, None)
        PAYMENT_MONTH.pop(get_user.id, None)
        return await _edit_payment_message(
            callback_query,
            f"""
<b>❌ {get_user.first_name} {get_user.last_name or ''} ᴛɪᴅᴀᴋ ᴅɪᴛᴀᴍʙᴀʜᴋᴀɴ ᴋᴇ ᴀɴɢɢᴏᴛᴀ ᴘʀᴇᴍɪᴜᴍ</b>
""",
        )

    if action == "home":
        if get_user.id in CONFIRM_PAYMENT:
            CONFIRM_PAYMENT.remove(get_user.id)
        buttons_home = BTN.START(callback_query)
        return await callback_query.edit_message_text(
            await MSG.START(callback_query),
            reply_markup=InlineKeyboardMarkup(buttons_home),
        )
