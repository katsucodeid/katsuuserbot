import asyncio
import secrets
import json
from io import BytesIO
from datetime import datetime
from urllib.parse import urlencode

from aiohttp import ClientSession
import qrcode
from dateutil.relativedelta import relativedelta
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pytz import timezone as pytz_timezone

from PyroUbot import *
from PyroUbot.core.helpers.i18n import translate_text
from PyroUbot.config import (
    PAKASIR_API_KEY,
    OWNER_IDS,
    is_owner,
    PAKASIR_PAYMENT_METHOD,
    PAKASIR_POLL_INTERVAL,
    PAKASIR_SLUG,
)

async def _payment_language(user_id):
    return await ubot.get_language(user_id, scope="user")


def _t(language, key, **kwargs):
    return translate_text(language, key, **kwargs)


CONFIRM_PAYMENT = []
PAYMENT_TIER = {}
PAYMENT_MONTH = {}
PAYMENT_PROMO = {}
PAYMENT_AMOUNT = {}
PAKASIR_CHECKER_TASK = None

PAKASIR_BASE_URL = "https://app.pakasir.com"
MANUAL_QRIS_IMAGE = "https://files.catbox.moe/ww1z9z.jpg"
PAYMENT_MODE_VAR = "PAYMENT_MODE"
PAYMENT_MODE_AUTO = "auto"
PAYMENT_MODE_MANUAL = "manual"
AUTO_DISCOUNT_VAR = "PAYMENT_AUTO_DISCOUNT"
PROMO_CODES_VAR = "PAYMENT_PROMO_CODES"
DEFAULT_AUTO_DISCOUNT = {"threshold": 40000, "percent": 12}
PACKAGE_PRICE = {
    "premium": 15000,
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


def _payment_mode_text(mode: str, language="id"):
    if mode == PAYMENT_MODE_MANUAL:
        return (
            translate_text(language, "payment_mode_manual_name"),
            translate_text(language, "payment_mode_manual_description"),
        )
    return (
        translate_text(language, "payment_mode_auto_name"),
        translate_text(language, "payment_mode_auto_description"),
    )


def _build_payment_mode_buttons(mode: str, include_owner_back: bool = False, language="id"):
    auto_prefix = "✅ " if mode == PAYMENT_MODE_AUTO else ""
    manual_prefix = "✅ " if mode == PAYMENT_MODE_MANUAL else ""
    keyboard = [
        [
            InlineKeyboardButton(
                f"{auto_prefix}{_t(language, 'payment_mode_auto_name')}",
                callback_data=f"payment_mode {PAYMENT_MODE_AUTO}",
            )
        ],
        [
            InlineKeyboardButton(
                f"{manual_prefix}{_t(language, 'payment_mode_manual_name')}",
                callback_data=f"payment_mode {PAYMENT_MODE_MANUAL}",
            )
        ],
    ]
    if include_owner_back:
        keyboard.append([InlineKeyboardButton(_t("id", "btn_owner_menu"), callback_data="owner_menu_home")])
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


def _format_rupiah(amount: int):
    return f"Rp{int(amount):,}".replace(",", ".")


def _safe_json_loads(value, default):
    if not value:
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return default


async def _get_auto_discount_config():
    config = _safe_json_loads(await get_vars(bot.me.id, AUTO_DISCOUNT_VAR), DEFAULT_AUTO_DISCOUNT.copy())
    try:
        threshold = max(0, int(config.get("threshold", DEFAULT_AUTO_DISCOUNT["threshold"])))
        percent = max(0, min(100, int(config.get("percent", DEFAULT_AUTO_DISCOUNT["percent"]))))
    except (TypeError, ValueError):
        threshold = DEFAULT_AUTO_DISCOUNT["threshold"]
        percent = DEFAULT_AUTO_DISCOUNT["percent"]
    return {"threshold": threshold, "percent": percent}


async def _get_promo_codes():
    promos = _safe_json_loads(await get_vars(bot.me.id, PROMO_CODES_VAR), {})
    return promos if isinstance(promos, dict) else {}


async def _get_promo(code: str):
    if not code:
        return None
    return (await _get_promo_codes()).get(code.upper())


def _promo_description(promo: dict, language="id"):
    if not promo:
        return "-"
    reward_type = promo.get("type")
    value = int(promo.get("value", 0))
    if reward_type == "days":
        return _t(language, "promo_bonus_description", days=value)
    if reward_type == "discount_percent":
        return _t(language, "promo_percent_description", percent=value)
    if reward_type == "discount_fixed":
        return _t(language, "promo_fixed_description", amount=_format_rupiah(value))
    return _t(language, "promo_unknown")


def _promo_extra_days(promo: dict):
    return int(promo.get("value", 0)) if promo and promo.get("type") == "days" else 0


async def _amount_details(tier: str, months: int, promo: dict = None):
    base_amount = PACKAGE_PRICE[_normalise_tier(tier)] * months
    config = await _get_auto_discount_config()
    auto_discount = base_amount * config["percent"] // 100 if base_amount > config["threshold"] else 0
    promo_discount = 0
    if promo:
        if promo.get("type") == "discount_percent":
            promo_discount = base_amount * int(promo.get("value", 0)) // 100
        elif promo.get("type") == "discount_fixed":
            promo_discount = int(promo.get("value", 0))
    total_discount = min(base_amount, auto_discount + promo_discount)
    return {
        "base_amount": base_amount,
        "auto_discount": auto_discount,
        "promo_discount": promo_discount,
        "total_discount": total_discount,
        "amount": base_amount - total_discount,
        "extra_days": _promo_extra_days(promo),
        "discount_config": config,
    }


async def _amount_for(tier: str, months: int, promo: dict = None):
    return (await _amount_details(tier, months, promo))["amount"]


async def _payment_summary(tier: str, months: int, promo: dict = None, language="id"):
    detail = await _amount_details(tier, months, promo)
    lines = [
        f"<b>{_t(language, 'payment_product_amount')}</b> {_format_rupiah(detail['base_amount'])}",
    ]
    if detail["auto_discount"]:
        lines.append(f"<b>{_t(language, 'payment_auto_discount')}</b> -{_format_rupiah(detail['auto_discount'])}")
    if detail["promo_discount"]:
        lines.append(f"<b>{_t(language, 'payment_promo_discount')}</b> -{_format_rupiah(detail['promo_discount'])}")
    if detail["extra_days"]:
        lines.append(f"<b>{_t(language, 'payment_promo_bonus')}</b> {_t(language, 'payment_bonus_days', days=detail['extra_days'])}")
    lines.append(f"<b>{_t(language, 'payment_total_due')}</b> {_format_rupiah(detail['amount'])}")
    return "\n".join(lines), detail


async def _set_user_promo(user_id: int, promo_code: str = None):
    if not promo_code:
        PAYMENT_PROMO.pop(user_id, None)
        return None, None
    code = promo_code.upper()
    promo = await _get_promo(code)
    if promo:
        promo = {**promo, "code": code}
        PAYMENT_PROMO[user_id] = promo
        return code, promo
    PAYMENT_PROMO.pop(user_id, None)
    return code, None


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
    language = await _payment_language(user_id)
    tier = _normalise_tier(order.get("tier", "premium"))
    months = int(order.get("months", 1))
    extra_days = int(order.get("extra_days", 0) or 0)
    now = datetime.now(pytz_timezone("Asia/Jakarta"))
    expired = now + relativedelta(months=months, days=extra_days)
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
            "promo": order.get("promo", {}),
            "extra_days": extra_days,
            "detail": detail or {},
        },
    )
    await mark_pakasir_order_paid(order["order_id"], detail or {})

    buttons = [[InlineKeyboardButton(_t(language, "btn_create_userbot"), callback_data="buat_ubot")]]
    try:
        await bot.send_message(
            user_id,
            f"""
<blockquote><b>✅ {_t(language, 'paid_success')}</b>

<b>{_t(language, 'order_id_label')}</b> <code>{order['order_id']}</code>
<b>{_t(language, 'package_label')}</b> {PACKAGE_LABEL[tier]}
<b>{_t(language, 'duration_label')}</b> {months} bulan
<b>{_t(language, 'expired_label')}</b> {expired.strftime('%d-%m-%Y')}
<b>Nominal:</b> {_format_rupiah(int(order.get('amount', 0)))}
<b>No. Invoice:</b> <code>{invoice_id}</code>
<b>Tanggal pembayaran:</b> {datetime.now(pytz_timezone('Asia/Jakarta')).strftime('%d-%m-%Y %H:%M:%S')} WIB

<b>{_t(language, 'paid_active_create')}</b></blockquote>
""",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception:
        pass

    for owner_id in OWNER_IDS:
        try:
            await bot.send_message(
                owner_id,
                f"""
<b>✅ Pakasir payment paid</b>
<b>Order ID:</b> <code>{order['order_id']}</code>
<b>User ID:</b> <code>{user_id}</code>
<b>{_t(language, 'package_label')}</b> {PACKAGE_LABEL[tier]}
<b>{_t(language, 'duration_label')}</b> {months}{f" + {extra_days} hari bonus" if extra_days else ""}
<b>Amount:</b> {_format_rupiah(int(order.get('amount', 0)))}
<b>Invoice ID:</b> <code>{invoice_id}</code>
<b>Payment date:</b> {datetime.now(pytz_timezone('Asia/Jakarta')).strftime('%d-%m-%Y %H:%M:%S')} WIB
""".replace(",", "."),
            )
        except Exception:
            pass

    PAYMENT_TIER.pop(user_id, None)
    PAYMENT_MONTH.pop(user_id, None)
    PAYMENT_PROMO.pop(user_id, None)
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
    language = await _payment_language(user_id)
    tier = _normalise_tier(tier)
    promo = PAYMENT_PROMO.get(user_id)
    payment_summary, detail = await _payment_summary(tier, months, promo, language)
    amount = detail["amount"]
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
        original_amount=detail["base_amount"],
        discount_amount=detail["total_discount"],
        promo=promo or {},
        extra_days=detail["extra_days"],
    )
    await add_owner_audit(
        user_id,
        "pakasir_payment_created",
        user_id,
        {"tier": tier, "months": months, "order_id": order_id, "amount": amount, "promo": promo or {}},
    )
    await _ensure_pakasir_checker(client)

    buttons = [
        [InlineKeyboardButton("Informasi QRIS", url="https://katsucode.pages.dev/qris")],
        [InlineKeyboardButton(_t(language, "btn_check_payment"), callback_data=f"pakasir_check {order_id}")],
        [InlineKeyboardButton(_t(language, "btn_cancel_payment"), callback_data=f"pakasir_cancel {order_id}")],
    ]
    if not payment_number:
        buttons.insert(0, [InlineKeyboardButton(_t(language, "btn_pay_pakasir"), url=payment_url)])

    caption = f"""
<blockquote><b>{_t(language, 'invoice_pakasir_title')}</b>

<b>{_t(language, 'order_id_label')}</b> <code>{order_id}</code>
<b>{_t(language, 'package_label')}</b> {PACKAGE_LABEL[tier]}
<b>{_t(language, 'duration_label')}</b> {months}
{payment_summary}
<b>{_t(language, 'total_pakasir_label')}</b> {_format_rupiah(total_payment)}
<b>{_t(language, 'promo_label')}</b> {promo.get('code') if promo else '-'} ({_promo_description(promo, language)})
<b>{_t(language, 'payment_expired_label')}</b> {expired_at or '-'}

<b>{_t(language, 'scan_pakasir_instructions')}</b></blockquote>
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
            caption + "\n<b>{_t(language, 'pakasir_qr_unavailable')}</b>",
            reply_markup=InlineKeyboardMarkup(buttons),
            disable_web_page_preview=True,
        )
    return order


async def _send_manual_payment_invoice(user_id: int, tier: str, months: int):
    language = await _payment_language(user_id)
    tier = _normalise_tier(tier)
    promo = PAYMENT_PROMO.get(user_id)
    payment_summary, detail = await _payment_summary(tier, months, promo, language)
    amount = detail["amount"]
    PAYMENT_AMOUNT[user_id] = amount
    if user_id not in CONFIRM_PAYMENT:
        CONFIRM_PAYMENT.append(user_id)

    caption = f"""
<blockquote><b>{_t(language, 'invoice_manual_title')}</b>

<b>{_t(language, 'package_label')}</b> {PACKAGE_LABEL[tier]}
<b>{_t(language, 'duration_label')}</b> {months}
{payment_summary}
<b>{_t(language, 'promo_label')}</b> {promo.get('code') if promo else '-'} ({_promo_description(promo, language)})

<b>{_t(language, 'scan_qris_instructions')}</b></blockquote>
""".replace(",", ".")
    caption += "\n\n<b>Informasi pembayaran QRIS:</b> <a href='https://katsucode.pages.dev/qris'>Buka halaman QRIS</a>"
    await bot.send_photo(
        user_id,
        photo=MANUAL_QRIS_IMAGE,
        caption=caption,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Informasi QRIS", url="https://katsucode.pages.dev/qris")]
        ]),
    )


@PY.CALLBACK("^(confirm|ultra_confirm|upgrade_confirm)")
async def _(client, callback_query):
    user_id = int(callback_query.from_user.id)
    language = await _payment_language(user_id)
    confirm_data = callback_query.data.split()
    if callback_query.data.startswith("ultra_"):
        PAYMENT_TIER[user_id] = "ultra"
    elif callback_query.data.startswith("upgrade_"):
        PAYMENT_TIER[user_id] = "upgrade"
    tier = _normalise_tier(PAYMENT_TIER.get(user_id, "premium"))
    months = int(confirm_data[1]) if len(confirm_data) > 1 and confirm_data[1].isdigit() else int(PAYMENT_MONTH.get(user_id, 1))
    if not 1 <= months <= 12:
        return await callback_query.answer(_t(language, "months_range"), show_alert=True)
    PAYMENT_MONTH[user_id] = months
    PAYMENT_TIER[user_id] = tier
    amount = PACKAGE_PRICE[tier] * months
    kci_amount = {"premium": 150, "ultra": 250, "upgrade": 50}[tier] * months
    buttons = [
        [InlineKeyboardButton(f"🪙 Bayar dengan KCI ({kci_amount} KCI)", callback_data=f"kci_checkout {tier} {months}")],
        [InlineKeyboardButton(f"💳 Pembayaran biasa ({_format_rupiah(amount)})", callback_data=f"cash_checkout {tier} {months}")],
        [InlineKeyboardButton("⬅️ Kembali", callback_data="home")],
    ]
    await callback_query.message.edit_text(
        f"<b>🛒 Konfirmasi Pembelian</b>\n\nPaket: <b>{PACKAGE_LABEL[tier]}</b>\n"
        f"Durasi: <b>{months} bulan</b>\nNilai KCI: <b>1 KCI = Rp100</b>\nSilakan pilih metode pembayaran:",
        reply_markup=InlineKeyboardMarkup(buttons), disable_web_page_preview=True)
    await callback_query.answer()


@PY.CALLBACK("^kci_checkout")
async def kci_checkout_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    data = callback_query.data.split()
    if len(data) != 3 or data[1] not in {"premium", "ultra", "upgrade"} or not data[2].isdigit():
        return await callback_query.answer("Data pembelian KCI tidak valid.", show_alert=True)
    try:
        from PyroUbot.modules.katsucoin import purchase_with_kci
        result = await purchase_with_kci(user_id, data[1], int(data[2]))
    except ValueError as error:
        return await callback_query.answer(str(error), show_alert=True)
    except Exception as error:
        return await callback_query.answer(f"Gagal memproses KCI: {error}", show_alert=True)
    await callback_query.message.edit_text(result, disable_web_page_preview=True)
    await callback_query.answer("Pembelian KCI berhasil.")


@PY.CALLBACK("^cash_checkout")
async def cash_checkout_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    language = await _payment_language(user_id)
    data = callback_query.data.split()
    if len(data) != 3 or data[1] not in {"premium", "ultra", "upgrade"} or not data[2].isdigit():
        return await callback_query.answer("Data pembayaran tidak valid.", show_alert=True)
    tier, months = data[1], int(data[2])
    if not 1 <= months <= 12:
        return await callback_query.answer(_t(language, "months_range"), show_alert=True)
    PAYMENT_TIER[user_id] = tier
    PAYMENT_MONTH[user_id] = months
    if await _is_auto_payment_enabled():
        if not _is_pakasir_ready():
            return await callback_query.answer(_t(language, "payment_config_missing"), show_alert=True)
        await callback_query.message.delete()
        await _send_pakasir_invoice(client, user_id, tier, months)
    else:
        await callback_query.message.delete()
        await _send_manual_payment_invoice(user_id, tier, months)


@PY.CALLBACK("^(?:(?:ultra_|upgrade_)?(?:kurang|tambah))")
async def _(client, callback_query):
    user_id = int(callback_query.from_user.id)
    language = await _payment_language(user_id)
    data = callback_query.data.split()
    if len(data) != 2 or not data[1].isdigit():
        return await callback_query.answer(_t(language, "invalid_months"), show_alert=True)

    action, raw_months = data
    months = int(raw_months)
    if not 1 <= months <= 12:
        return await callback_query.answer(_t(language, "months_range"), show_alert=True)

    is_upgrade = action.startswith("upgrade_")
    is_ultra = action.startswith("ultra_")
    tier = "upgrade" if is_upgrade else "ultra" if is_ultra else "premium"
    operation = action.rsplit("_", 1)[-1]

    if operation == "kurang":
        months = max(1, months - 1)
    else:
        months = min(12, months + 1)

    PAYMENT_TIER[user_id] = tier
    PAYMENT_MONTH[user_id] = months
    PAYMENT_PROMO.pop(user_id, None)

    payment_summary, detail = await _payment_summary(tier, months, None, language)
    buttons = BTN.PLUS_MINUS(
        months,
        user_id,
        callback_prefix="upgrade_" if is_upgrade else "ultra_" if is_ultra else "",
        language=language,
    )
    mode = await _get_payment_mode()
    _, mode_description = _payment_mode_text(mode, language)
    package_label = (
        "🚀 Upgrade Premium ke Ultra Premium" if is_upgrade
        else "🚀 Paket Ultra Premium" if is_ultra
        else _t(language, "payment_title")
    )
    await callback_query.message.edit_text(
        await MSG.TEXT_PAYMENT(
            PACKAGE_PRICE[tier], detail["amount"], months, user_id
        )
        + f"\n\n{payment_summary}\n<b>{package_label} · {mode_description}</b>",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    await callback_query.answer()
@PY.CALLBACK("^(pakasir_check|pakasir_cancel)")
async def _(client, callback_query):
    language = await _payment_language(callback_query.from_user.id)
    data = callback_query.data.split(maxsplit=1)
    if len(data) < 2:
        return await callback_query.answer(_t(language, "order_missing"), show_alert=True)

    action, order_id = data
    order = await get_pakasir_order(order_id)
    if not order:
        return await callback_query.answer(_t(language, "invoice_missing"), show_alert=True)
    if callback_query.from_user.id != int(order["user_id"]) and not is_owner(callback_query.from_user.id):
        return await callback_query.answer(_t(language, "invoice_not_yours"), show_alert=True)

    if action == "pakasir_cancel":
        if order.get("status") == "paid":
            return await callback_query.answer(_t(language, "invoice_paid_cancel"), show_alert=True)
        await mark_pakasir_order_failed(order_id, "cancelled", {"cancelled_by": callback_query.from_user.id})
        await callback_query.message.edit_text(_t(language, "invoice_cancelled", order_id=order_id))
        return

    if order.get("status") == "paid":
        return await callback_query.answer(_t(language, "payment_already_paid"), show_alert=True)

    await callback_query.answer(_t(language, "payment_checking"))
    status = await _check_single_order(client, order)
    if status == "paid":
        await callback_query.message.edit_text(
            f"✅ Pembayaran <code>{order_id}</code> berhasil. Status akun sudah otomatis aktif."
        )
    else:
        await callback_query.answer(_t(language, "payment_status", status=status), show_alert=True)


@PY.BOT("buy|beli|upgradeultra")
@PY.PRIVATE
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    args = message.text.split()
    if len(args) < 2:
        return await message.reply_text(
            _t(language, "buy_usage")
        )

    command = args[0].lstrip("/").lower()
    tier = "upgrade" if command == "upgradeultra" else args[1].lower()
    if tier not in {"premium", "ultra", "upgrade"}:
        return await message.reply_text(_t(language, "package_invalid"))

    months_arg_index = 1 if command == "upgradeultra" else 2
    months = 1
    if len(args) > months_arg_index:
        if not args[months_arg_index].isdigit():
            return await message.reply_text(_t(language, "months_number"))
        months = int(args[months_arg_index])
    if months < 1 or months > 12:
        return await message.reply_text(_t(language, "months_range"))

    promo_code = args[months_arg_index + 1] if len(args) > months_arg_index + 1 else None
    requested_code, promo = await _set_user_promo(message.from_user.id, promo_code)
    if requested_code and not promo:
        return await message.reply_text(_t(language, "promo_not_found", code=requested_code))

    PAYMENT_TIER[message.from_user.id] = tier
    PAYMENT_MONTH[message.from_user.id] = months
    if await _is_auto_payment_enabled():
        if not _is_pakasir_ready():
            return await message.reply_text(_t(language, "payment_config_missing"))
        await _ensure_pakasir_checker(client)
        await _send_pakasir_invoice(client, message.from_user.id, tier, months)
    else:
        await _send_manual_payment_invoice(message.from_user.id, tier, months)


async def _promo_help_text(language="id"):
    config = await _get_auto_discount_config()
    return translate_text(
        language,
        "promo_help",
        premium=_format_rupiah(PACKAGE_PRICE["premium"]),
        ultra=_format_rupiah(PACKAGE_PRICE["ultra"]),
        upgrade=_format_rupiah(PACKAGE_PRICE["upgrade"]),
        threshold=_format_rupiah(config["threshold"]),
        percent=config["percent"],
    )


@PY.BOT("promohelp|promobantuan")
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    await message.reply_text(await _promo_help_text(language))


@PY.BOT("setdiskon")
@PY.UBOT("setdiskon")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    args = (message.text or "").split()
    if len(args) != 3 or not args[1].isdigit() or not args[2].isdigit():
        config = await _get_auto_discount_config()
        return await message.reply_text(
            _t(language, "setdiscount_usage")
            + " | Pengaturan saat ini: "
            + f"<b>{config['percent']}%</b> untuk transaksi di atas "
            + f"<b>{_format_rupiah(config['threshold'])}</b>."
        )

    percent = int(args[1])
    threshold_thousands = int(args[2])
    if percent < 0 or percent > 100:
        return await message.reply_text(_t(language, "discount_percent_range"))
    if threshold_thousands < 0 or threshold_thousands > 100000000:
        return await message.reply_text("Jumlah minimal harus 0 sampai 100.000.000 ribu.")

    threshold = threshold_thousands * 1000
    config = {"threshold": threshold, "percent": percent}
    await set_vars(bot.me.id, AUTO_DISCOUNT_VAR, json.dumps(config))
    await add_owner_audit(message.from_user.id, "auto_discount_changed", message.from_user.id, config)
    await message.reply_text(
        _t(language, "discount_updated", amount=_format_rupiah(threshold), percent=percent)
    )


@PY.BOT("addpromo|setpromo")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    args = message.text.split()
    if len(args) != 4:
        return await message.reply_text(_t(language, "addpromo_usage"))
    code = args[1].upper()
    reward_type = args[2].lower()
    if not args[3].isdigit():
        return await message.reply_text(_t(language, "reward_number"))
    value = int(args[3])
    type_map = {
        "day": "days",
        "days": "days",
        "hari": "days",
        "percent": "discount_percent",
        "persen": "discount_percent",
        "diskon": "discount_percent",
        "fixed": "discount_fixed",
        "nominal": "discount_fixed",
        "potongan": "discount_fixed",
    }
    mapped_type = type_map.get(reward_type)
    if not mapped_type:
        return await message.reply_text(_t(language, "reward_type"))
    if mapped_type == "discount_percent" and value > 100:
        return await message.reply_text(_t(language, "discount_max"))
    promos = await _get_promo_codes()
    promos[code] = {"type": mapped_type, "value": value}
    await set_vars(bot.me.id, PROMO_CODES_VAR, json.dumps(promos))
    await add_owner_audit(message.from_user.id, "promo_saved", message.from_user.id, {"code": code, **promos[code]})
    await message.reply_text(_t(language, "promo_saved", code=code, description=_promo_description(promos[code], language)))


@PY.BOT("delpromo")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    args = message.text.split(maxsplit=1)
    if len(args) != 2:
        return await message.reply_text(_t(language, "delpromo_usage"))
    code = args[1].strip().upper()
    promos = await _get_promo_codes()
    if code not in promos:
        return await message.reply_text(_t(language, "promo_not_found", code=code))
    removed = promos.pop(code)
    await set_vars(bot.me.id, PROMO_CODES_VAR, json.dumps(promos))
    await add_owner_audit(message.from_user.id, "promo_deleted", message.from_user.id, {"code": code, **removed})
    await message.reply_text(_t(language, "promo_deleted", code=code))


@PY.BOT("listpromo")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    promos = await _get_promo_codes()
    if not promos:
        return await message.reply_text(_t(language, "promo_none"))
    lines = [_t(language, "promo_list_title")]
    for code, promo in sorted(promos.items()):
        lines.append(f"• <code>{code}</code> — {_promo_description(promo, language)}")
    await message.reply_text("\n".join(lines))


@PY.BOT("paymentmode|modebayar")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    mode = await _get_payment_mode()
    label, description = _payment_mode_text(mode, language)
    await message.reply_text(
        f"""
<blockquote><b>{_t(language, 'payment_mode_title')}</b>

<b>{_t(language, 'payment_mode_current')}</b> {label}
<b>{_t(language, 'payment_mode_description')}</b> {description}

<b>{_t(language, 'payment_mode_instructions')}</b></blockquote>
""",
        reply_markup=_build_payment_mode_buttons(mode, language=language),
    )


@PY.CALLBACK("^payment_mode")
async def _(client, callback_query):
    language = await _payment_language(callback_query.from_user.id)
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer(_t(language, "owner_only"), show_alert=True)

    data = callback_query.data.split(maxsplit=1)
    if len(data) < 2 or data[1] not in {PAYMENT_MODE_AUTO, PAYMENT_MODE_MANUAL}:
        return await callback_query.answer(_t(language, "mode_invalid"), show_alert=True)

    mode = data[1]
    await set_vars(bot.me.id, PAYMENT_MODE_VAR, mode)
    label, description = _payment_mode_text(mode, language)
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
<blockquote><b>{_t(language, 'mode_updated')}</b>

<b>{_t(language, 'mode_current')}</b> {label}
<b>{_t(language, 'payment_mode_description')}</b> {description}</blockquote>
"""
    updated_markup = _build_payment_mode_buttons(mode, include_owner_back=include_owner_back, language=language)
    if getattr(callback_query.message, "photo", None) or getattr(callback_query.message, "caption", None):
        await callback_query.message.edit_caption(updated_text, reply_markup=updated_markup)
    else:
        await callback_query.message.edit_text(updated_text, reply_markup=updated_markup)
    await callback_query.answer(_t(language, "payment_mode_label", label=label))


@bot.on_message(filters.private & (filters.photo | filters.document), group=0)
async def _(client, message):
    user_id = message.from_user.id if message.from_user else 0
    language = await _payment_language(user_id) if user_id else "id"
    if user_id not in CONFIRM_PAYMENT:
        return

    mode = await _get_payment_mode()
    if mode != PAYMENT_MODE_MANUAL:
        CONFIRM_PAYMENT.remove(user_id)
        return

    tier = _normalise_tier(PAYMENT_TIER.get(user_id, "premium"))
    months = int(PAYMENT_MONTH.get(user_id, 1))
    promo = PAYMENT_PROMO.get(user_id)
    payment_summary, detail = await _payment_summary(tier, months, promo, language)
    amount = detail["amount"]
    payment_tier = "ultra" if tier in {"ultra", "upgrade"} else "premium"
    user_name = f"{message.from_user.first_name or ''} {message.from_user.last_name or ''}".strip()
    caption = f"""
<blockquote><b>{_t(language, 'receipt_title')}</b>

<b>{_t(language, 'receipt_user')}</b> <a href=tg://user?id={user_id}>{user_name or user_id}</a>
<b>{_t(language, 'receipt_user_id')}</b> <code>{user_id}</code>
<b>{_t(language, 'receipt_package')}</b> {PACKAGE_LABEL[tier]}
<b>{_t(language, 'receipt_duration')}</b> {months}
{payment_summary}
<b>{_t(language, 'receipt_promo')}</b> {promo.get('code') if promo else '-'} ({_promo_description(promo, language)})

<b>{_t(language, 'receipt_instructions')}</b></blockquote>
""".replace(",", ".")
    owner_language = await _payment_language(OWNER_ID)
    buttons = BTN.ADD_EXP(user_id, payment_tier=payment_tier, language=owner_language)

    delivered = 0
    errors = []
    for owner_id in OWNER_IDS:
        try:
            if message.photo:
                await bot.send_photo(owner_id, message.photo.file_id, caption=caption, reply_markup=buttons)
            else:
                await bot.send_document(owner_id, message.document.file_id, caption=caption, reply_markup=buttons)
            delivered += 1
        except Exception as error:
            errors.append(str(error))
    if not delivered:
        return await message.reply_text(_t(language, "receipt_forward_failed", error="; ".join(errors)))

    CONFIRM_PAYMENT.remove(user_id)
    await message.reply_text(
        _t(language, "receipt_sent")
    )


@PY.BOT("pakasirpending")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    await _ensure_pakasir_checker(client)
    orders = await get_pending_pakasir_orders(limit=10)
    if not orders:
        return await message.reply_text(_t(language, "no_pending_invoices"))
    lines = [_t(language, "pending_invoices_title")]
    for order in orders:
        lines.append(
            f"• <code>{order['order_id']}</code> | <code>{order['user_id']}</code> | {order['tier']} | Rp{int(order['amount']):,}".replace(",", ".")
        )
    await message.reply_text("\n".join(lines))


@PY.BOT("pakasirsim")
@PY.OWNER
async def _(client, message):
    language = await _payment_language(message.from_user.id)
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        return await message.reply_text(_t(language, "simulation_usage"))
    order = await get_pakasir_order(args[1])
    if not order:
        return await message.reply_text(_t(language, "invoice_missing"))
    payload = {
        "project": PAKASIR_SLUG,
        "order_id": order["order_id"],
        "amount": int(order["amount"]),
        "api_key": PAKASIR_API_KEY,
    }
    result = await _request_json("POST", f"{PAKASIR_BASE_URL}/api/paymentsimulation", json=payload)
    await message.reply_text(_t(language, "simulation_sent", result=result))


async def _approve_manual_receipt(client, owner_id, target_user, tier, months=None, unlimited=False):
    """Grant a manually verified payment with a finite or unlimited duration."""
    user_id = int(target_user.id)
    language = await _payment_language(user_id)
    tier = _normalise_tier(tier)
    is_ultra = tier in {"ultra", "upgrade"}
    invoice_tier = "ultra" if is_ultra else "premium"
    promo = PAYMENT_PROMO.get(user_id)
    extra_days = _promo_extra_days(promo)
    if unlimited:
        await set_unlimited_expired(user_id)
        duration_text = "Unlimited (tidak terbatas)"
        invoice_months = 0
    else:
        months = int(months)
        if not 1 <= months <= 1200:
            raise ValueError("Durasi harus 1 sampai 1.200 bulan.")
        now = datetime.now(pytz_timezone("Asia/Jakarta"))
        expired = now + relativedelta(months=months, days=extra_days)
        await rem_unlimited_expired(user_id)
        await set_expired_date(user_id, expired)
        duration_text = f"{months} bulan"
        invoice_months = months

    if is_ultra:
        await add_to_vars(client.me.id, "ULTRA_PREM", user_id)
        await remove_from_vars(client.me.id, "PREM_USERS", user_id)
    else:
        await add_to_vars(client.me.id, "PREM_USERS", user_id)
        await remove_from_vars(client.me.id, "ULTRA_PREM", user_id)

    invoice_amount = PAYMENT_AMOUNT.get(user_id)
    if invoice_amount is None:
        invoice_amount = 0 if unlimited else await _amount_for(tier, int(months), promo)
    invoice_id = await create_owner_invoice(
        user_id, invoice_tier, invoice_months, invoice_amount, owner_id, status="paid"
    )
    await add_owner_audit(
        owner_id, "payment_approved", user_id,
        {"tier": tier, "months": invoice_months, "unlimited": unlimited,
         "extra_days": extra_days, "promo": promo or {}, "invoice_id": invoice_id},
    )
    try:
        buttons = [[InlineKeyboardButton(_t(language, "btn_create_userbot"), callback_data="buat_ubot")]]
        await bot.send_message(
            user_id,
            f"<blockquote><b>✅ Pembayaran disetujui</b>\n\n"
            f"<b>Paket:</b> {PACKAGE_LABEL[tier]}\n"
            f"<b>Durasi:</b> {duration_text}\n"
            f"<b>Masa aktif:</b> {'Tidak terbatas' if unlimited else expired.strftime('%d-%m-%Y')}\n"
            f"<b>Status:</b> Aktif\n"
            f"<b>Nominal:</b> {_format_rupiah(invoice_amount)}\n"
            f"<b>No. Bukti/Invoice:</b> <code>{invoice_id}</code>\n"
            f"<b>Tanggal verifikasi:</b> {datetime.now(pytz_timezone('Asia/Jakarta')).strftime('%d-%m-%Y %H:%M:%S')} WIB</blockquote>",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception:
        pass
    PAYMENT_TIER.pop(user_id, None)
    PAYMENT_MONTH.pop(user_id, None)
    PAYMENT_PROMO.pop(user_id, None)
    PAYMENT_AMOUNT.pop(user_id, None)
    return f"✅ {target_user.first_name} berhasil diaktifkan sebagai {invoice_tier}. Durasi: {duration_text}."


@PY.CALLBACK("^custom_exp")
async def _(client, callback_query):
    if not is_owner(callback_query.from_user.id):
        return await callback_query.answer(_t("id", "owner_only"), show_alert=True)
    data = callback_query.data.split()
    if len(data) != 3:
        return await callback_query.answer("Data custom durasi tidak valid.", show_alert=True)
    user_id, tier = int(data[1]), _normalise_tier(data[2])
    await callback_query.message.reply_text(
        "✍️ <b>Custom durasi pembayaran</b>\n"
        f"Target: <code>{user_id}</code> · Paket: <b>{PACKAGE_LABEL[tier]}</b>\n\n"
        "Kirim perintah berikut dengan jumlah bulan yang diinginkan (1–1.200):\n"
        f"<code>/approvecustom {user_id} {tier} JUMLAH_BULAN</code>\n"
        "Contoh: <code>/approvecustom 123456789 ultra 18</code>"
    )
    await callback_query.answer("Instruksi custom durasi dikirim.")


@PY.BOT("approvecustom")
@PY.OWNER
async def _(client, message):
    args = (message.text or "").split()
    if len(args) != 4 or not args[1].isdigit() or args[2].lower() not in {"premium", "ultra"} or not args[3].isdigit():
        return await message.reply_text(
            "Format: <code>/approvecustom user_id premium|ultra bulan</code>\n"
            "Contoh: <code>/approvecustom 123456789 ultra 18</code>"
        )
    user_id, tier, months = int(args[1]), args[2].lower(), int(args[3])
    if not 1 <= months <= 1200:
        return await message.reply_text("Durasi harus 1 sampai 1.200 bulan.")
    try:
        target = await bot.get_users(user_id)
        result = await _approve_manual_receipt(client, message.from_user.id, target, tier, months=months)
    except Exception as error:
        return await message.reply_text(f"Gagal mengaktifkan pembayaran: <code>{error}</code>")
    await message.reply_text(result)


@PY.CALLBACK("^(success|success_ultra|success_unlimited|failed|home)")
async def _(client, callback_query):
    language = await _payment_language(callback_query.from_user.id)
    query = callback_query.data.split()
    if len(query) < 2:
        return await callback_query.answer(_t(language, "button_data_missing"), show_alert=True)

    action = query[0]
    try:
        get_user = await bot.get_users(int(query[1]))
    except Exception as error:
        return await callback_query.answer(_t(language, "user_not_found", error=error), show_alert=True)

    if action in {"success", "success_ultra", "success_unlimited", "failed"} and not is_owner(callback_query.from_user.id):
        return await callback_query.answer(_t(language, "owner_only"), show_alert=True)

    if action in {"success", "success_ultra", "success_unlimited", "failed"}:
        await callback_query.answer(_t(language, "payment_processing"))

    if action in {"success", "success_ultra", "success_unlimited"}:
        tier = (
            "ultra" if action == "success_ultra"
            else _normalise_tier(query[2]) if action == "success_unlimited" and len(query) > 2
            else _normalise_tier(PAYMENT_TIER.get(get_user.id, "premium"))
        )
        unlimited = action == "success_unlimited"
        if unlimited:
            result = await _approve_manual_receipt(client, callback_query.from_user.id, get_user, tier, unlimited=True)
        else:
            if len(query) < 3:
                return await callback_query.answer(_t(language, "months_data_missing"), show_alert=True)
            try:
                months = int(query[2])
                if months < 1 or months > 1200:
                    raise ValueError
            except (TypeError, ValueError):
                return await callback_query.answer("Durasi harus 1 sampai 1.200 bulan.", show_alert=True)
            result = await _approve_manual_receipt(client, callback_query.from_user.id, get_user, tier, months=months)
        return await _edit_payment_message(callback_query, result)

    if action == "failed":
        target_language = await _payment_language(get_user.id)
        buttons = [[InlineKeyboardButton(_t(target_language, "btn_pay_now"), callback_data="bayar_dulu")]]
        try:
            await bot.send_message(
                get_user.id,
                _t(target_language, "payment_rejected"),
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
        PAYMENT_PROMO.pop(get_user.id, None)
        PAYMENT_AMOUNT.pop(get_user.id, None)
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
