"""KatsuCoinID internal economy for the Katsu Userbot main Telegram bot.

KCI balances in this module are internal bot credits. They are not blockchain
assets, cannot be withdrawn as rupiah, and do not establish a market price.
"""
import asyncio
import html
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import quote

from dateutil.relativedelta import relativedelta
from pymongo.errors import DuplicateKeyError
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *
from PyroUbot.config import DEVS, is_owner
from PyroUbot.core.database import mongodb

__MODULE__ = "KatsuCoinID"
__HELP__ = """
<blockquote><b>🪙 KATSUCOINID (KCI)</b>

• <code>/kci</code> — melihat wallet dan saldo.
• Tombol KatsuCoinID di /start — panel wallet, daily, referral, dan riwayat.
• <code>/dailykci</code> — klaim reward harian.
• <code>/tf user_id jumlah</code> — transfer KCI.
• <code>/kcitx</code> — riwayat transaksi.
• <code>/buykci premium 1</code> — membeli Premium dengan KCI.
• <code>/buykci ultra 1</code> — membeli Ultra Premium dengan KCI.
• <code>/upgradekci 1</code> — upgrade Premium ke Ultra.
• <code>/kciaward user_id jumlah alasan</code> — reward khusus Owner/Developer.
• <code>/referral</code> — link referral dan statistik.

<i>KCI saat ini adalah kredit internal bot, bukan aset blockchain atau saldo rupiah yang dapat dicairkan.</i>
</blockquote>
"""

WALLETS = mongodb.katsucoin_wallets
TRANSACTIONS = mongodb.katsucoin_transactions
DAILY_CLAIMS = mongodb.katsucoin_daily_claims
REFERRALS = mongodb.katsucoin_referrals
JAKARTA = ZoneInfo("Asia/Jakarta")

WELCOME_REWARD = 5
DAILY_REWARD = 2
REFERRAL_REWARD = 10
REFERENCE_PRICE_IDR = 100

# KCI package pricing uses Rp100/KCI. Userbot/Premium is Rp15,000/month;
# Ultra Premium is Rp25,000/month; Premium-to-Ultra upgrade is Rp5,000/month.
PACKAGE_KCI = {"premium": 150, "ultra": 250, "upgrade": 50}
PACKAGE_LABEL = {"premium": "Premium", "ultra": "Ultra Premium", "upgrade": "Upgrade Premium ke Ultra Premium"}
_economy_lock = asyncio.Lock()


def _is_kci_privileged(user_id: int) -> bool:
    """Owner and configured developers have an unlimited KCI spending balance."""
    return is_owner(user_id) or int(user_id) in {int(value) for value in DEVS}


def _fmt(value: int) -> str:
    return f"{int(value):,}".replace(",", ".")


def _now() -> datetime:
    return datetime.now(JAKARTA)


async def _ensure_wallet(user_id: int, first_name: str = ""):
    user_id = int(user_id)
    result = await WALLETS.update_one(
        {"_id": user_id},
        {"$setOnInsert": {
            "balance": 0,
            "created_at": datetime.now(timezone.utc),
        }, "$set": {"first_name": (first_name or "")[:64]}},
        upsert=True,
    )
    return result.upserted_id is not None


async def _wallet_balance(user_id: int) -> int:
    if _is_kci_privileged(user_id):
        return 0
    wallet = await WALLETS.find_one({"_id": int(user_id)}, {"balance": 1})
    return max(0, int((wallet or {}).get("balance", 0)))


async def _credit(user_id: int, amount: int):
    if amount <= 0 or _is_kci_privileged(user_id):
        return
    await _ensure_wallet(user_id)
    await WALLETS.update_one({"_id": int(user_id)}, {"$inc": {"balance": int(amount)}})


async def _record(kind: str, amount: int, from_id=None, to_id=None, detail=None):
    await TRANSACTIONS.insert_one({
        "type": kind,
        "amount": int(amount),
        "from_id": int(from_id) if from_id is not None else None,
        "to_id": int(to_id) if to_id is not None else None,
        "detail": detail or {},
        "created_at": datetime.now(timezone.utc),
    })


async def _notify(user_id: int, text: str) -> bool:
    try:
        await bot.send_message(int(user_id), text, disable_web_page_preview=True)
        return True
    except Exception:
        return False


async def register_start_and_referral(user_id: int, first_name: str = "", payload: str = None):
    """Create a first-time wallet and safely attribute a Telegram deep-link referral."""
    created = await _ensure_wallet(user_id, first_name)
    if not created:
        return False
    if not _is_kci_privileged(user_id):
        await _credit(user_id, WELCOME_REWARD)
        await _record("welcome_reward", WELCOME_REWARD, to_id=user_id)
    if payload and payload.startswith("ref_"):
        try:
            referrer_id = int(payload[4:])
        except (TypeError, ValueError):
            referrer_id = 0
        if referrer_id and referrer_id not in {int(user_id), int(bot.me.id)}:
            await _ensure_wallet(referrer_id)
            try:
                await REFERRALS.insert_one({"_id": int(user_id), "referrer_id": referrer_id,
                    "created_at": datetime.now(timezone.utc), "reward": REFERRAL_REWARD})
            except DuplicateKeyError:
                pass
            else:
                await _credit(referrer_id, REFERRAL_REWARD)
                await _record("referral_reward", REFERRAL_REWARD, from_id=user_id, to_id=referrer_id,
                    detail={"referred_user_id": int(user_id)})
                await _notify(referrer_id, "🎉 <b>Referral KatsuCoinID berhasil!</b>\n"
                    f"Pengguna baru <code>{int(user_id)}</code> bergabung melalui link kamu.\n"
                    f"Reward: <b>+{_fmt(REFERRAL_REWARD)} KCI</b>")
    return True


async def _referral_link(user_id: int) -> str:
    username = getattr(bot.me, "username", None)
    return f"https://t.me/{username}?start=ref_{int(user_id)}" if username else ""


async def _edit_kci_message(message, text, reply_markup=None):
    if getattr(message, "photo", None):
        return await message.edit_caption(text, reply_markup=reply_markup)
    return await message.edit_text(text, reply_markup=reply_markup)


async def _kci_panel_text(user_id: int) -> str:
    await _ensure_wallet(user_id)
    balance = "∞ (Owner/Developer)" if _is_kci_privileged(user_id) else f"{_fmt(await _wallet_balance(user_id))} KCI"
    referrals = await REFERRALS.count_documents({"referrer_id": int(user_id)})
    return ("<b>🪙 KATSUCOINID</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"<b>Saldo:</b> <code>{balance}</code>\n"
        "<b>Nilai acuan:</b> 1 KCI = Rp100\n"
        "<b>Userbot 1 bulan:</b> 150 KCI (Rp15.000)\n"
        f"<b>Bonus awal:</b> {WELCOME_REWARD} KCI · <b>Daily:</b> {DAILY_REWARD} KCI\n"
        f"<b>Referral berhasil:</b> {referrals} pengguna · +{REFERRAL_REWARD} KCI/referral\n\n"
        "KCI adalah kredit internal KatsuCode, bukan aset blockchain dan tidak dapat dicairkan menjadi Rupiah.")


async def _apply_subscription(user_id: int, tier: str, months: int):
    now = _now()
    current_expiry = await get_expired_date(user_id)
    base = now
    if isinstance(current_expiry, datetime):
        if current_expiry.tzinfo is None:
            current_expiry = current_expiry.replace(tzinfo=timezone.utc).astimezone(JAKARTA)
        if current_expiry > now:
            base = current_expiry
    expiry = base + relativedelta(months=months)
    await set_expired_date(user_id, expiry)

    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    if tier == "ultra":
        if user_id not in ultra_users:
            await add_to_vars(bot.me.id, "ULTRA_PREM", user_id)
        await remove_from_vars(bot.me.id, "PREM_USERS", user_id)
    else:
        if user_id not in premium_users:
            await add_to_vars(bot.me.id, "PREM_USERS", user_id)
        await remove_from_vars(bot.me.id, "ULTRA_PREM", user_id)
    return expiry


async def _charge(user_id: int, amount: int):
    """Charge a finite wallet; privileged accounts spend from their unlimited role."""
    if _is_kci_privileged(user_id):
        return
    result = await WALLETS.update_one(
        {"_id": int(user_id), "balance": {"$gte": int(amount)}},
        {"$inc": {"balance": -int(amount)}},
    )
    if result.modified_count != 1:
        raise ValueError("Saldo KCI tidak mencukupi.")


@PY.BOT("kci|walletkci")
@PY.PRIVATE
async def kci_wallet(client, message: Message):
    user = message.from_user
    user_id = int(user.id)
    created = await _ensure_wallet(user_id, user.first_name or "")
    if created and not _is_kci_privileged(user_id):
        await _credit(user_id, WELCOME_REWARD)
        await _record("welcome_reward", WELCOME_REWARD, to_id=user_id)

    if _is_kci_privileged(user_id):
        balance_text = "∞ (Unlimited — Owner/Developer)"
    else:
        balance_text = f"{_fmt(await _wallet_balance(user_id))} KCI"

    await message.reply_text(
        "<b>🪙 KatsuCoinID Wallet</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"<b>Nama:</b> {html.escape(user.first_name or 'Pengguna')}\n"
        f"<b>User ID:</b> <code>{user_id}</code>\n"
        f"<b>Saldo:</b> <code>{balance_text}</code>\n"
        f"<b>Harga acuan:</b> Rp{_fmt(REFERENCE_PRICE_IDR)} / KCI\n\n"
        f"🎁 Bonus pendaftaran: {WELCOME_REWARD} KCI (sekali untuk wallet baru).\n"
        f"📅 Reward harian: {DAILY_REWARD} KCI melalui /dailykci.\n"
        "Gunakan /tf <user_id> <jumlah> untuk transfer.\n"
        "Gunakan /kcitx untuk melihat riwayat transaksi.\n\n"
        "<i>Saldo ini merupakan kredit internal bot, bukan aset blockchain atau saldo rupiah yang dapat dicairkan.</i>"
    )


@PY.CALLBACK("^kci_panel$")
async def kci_panel_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    text = await _kci_panel_text(user_id)
    buttons = [
        [InlineKeyboardButton("🎁 Klaim Daily Reward", callback_data="kci_daily_panel")],
        [InlineKeyboardButton("🔗 Link Referral Saya", callback_data="kci_referral_panel")],
        [InlineKeyboardButton("📜 Riwayat KCI", callback_data="kci_history_panel")],
    ]
    try:
        await _edit_kci_message(callback_query.message, text, InlineKeyboardMarkup(buttons))
    except Exception:
        await bot.send_message(user_id, text, reply_markup=InlineKeyboardMarkup(buttons))
    await callback_query.answer()


@PY.CALLBACK("^kci_referral_panel$")
async def kci_referral_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    link = await _referral_link(user_id)
    count = await REFERRALS.count_documents({"referrer_id": user_id})
    if not link:
        return await callback_query.answer("Username bot belum tersedia.", show_alert=True)
    share_url = "https://t.me/share/url?url=" + quote(link, safe="") + "&text=" + quote("Gabung KatsuCode dan kumpulkan KatsuCoinID (KCI) lewat link ini!", safe="")
    text = ("<b>🔗 REFERRAL KATSUCOINID</b>\n\n"
        f"Link kamu:\n<code>{link}</code>\n\n"
        f"Referral berhasil: <b>{count}</b> pengguna\n"
        f"Reward: <b>+{REFERRAL_REWARD} KCI</b> untuk setiap pengguna baru yang memulai bot lewat link kamu.\n"
        "Satu akun hanya dapat dihitung satu kali; referral diri sendiri tidak berlaku.")
    buttons = [[InlineKeyboardButton("📤 Bagikan Link", url=share_url)],
        [InlineKeyboardButton("⬅️ Kembali ke KCI", callback_data="kci_panel")]]
    await _edit_kci_message(callback_query.message, text, InlineKeyboardMarkup(buttons))
    await callback_query.answer()


@PY.CALLBACK("^kci_daily_panel$")
async def kci_daily_panel_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    await _ensure_wallet(user_id)
    if _is_kci_privileged(user_id):
        return await callback_query.answer("Akun Owner/Developer memiliki saldo unlimited.", show_alert=True)
    claim_id = f"{user_id}:{_now().date().isoformat()}"
    async with _economy_lock:
        try:
            await DAILY_CLAIMS.insert_one({"_id": claim_id, "user_id": user_id,
                "amount": DAILY_REWARD, "created_at": datetime.now(timezone.utc)})
        except DuplicateKeyError:
            return await callback_query.answer("Daily reward sudah diklaim hari ini.", show_alert=True)
        await _credit(user_id, DAILY_REWARD)
        await _record("daily_reward", DAILY_REWARD, to_id=user_id)
    await callback_query.answer(f"+{DAILY_REWARD} KCI berhasil diklaim!", show_alert=True)
    text = await _kci_panel_text(user_id)
    buttons = [
        [InlineKeyboardButton("🎁 Klaim Daily Reward", callback_data="kci_daily_panel")],
        [InlineKeyboardButton("🔗 Link Referral Saya", callback_data="kci_referral_panel")],
        [InlineKeyboardButton("📜 Riwayat KCI", callback_data="kci_history_panel")],
    ]
    await _edit_kci_message(callback_query.message, text, InlineKeyboardMarkup(buttons))


@PY.CALLBACK("^kci_history_panel$")
async def kci_history_panel_callback(client, callback_query):
    user_id = int(callback_query.from_user.id)
    cursor = TRANSACTIONS.find({"$or": [{"from_id": user_id}, {"to_id": user_id}]}).sort("created_at", -1).limit(10)
    rows = [row async for row in cursor]
    if not rows:
        return await callback_query.answer("Belum ada riwayat transaksi KCI.", show_alert=True)
    lines = ["<b>📜 Riwayat KatsuCoinID (10 terbaru)</b>"]
    for row in rows:
        when = row.get("created_at")
        if isinstance(when, datetime):
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            date_text = when.astimezone(JAKARTA).strftime("%d-%m-%Y %H:%M")
        else:
            date_text = "-"
        direction = "Masuk" if row.get("to_id") == user_id else "Keluar"
        lines.append(f"• {date_text} · {html.escape(str(row.get('type', 'transaction')))} · {direction} · <b>{_fmt(row.get('amount', 0))} KCI</b>")
    await _edit_kci_message(callback_query.message, "\n".join(lines),
        InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Kembali", callback_data="kci_panel")]]))
    await callback_query.answer()


@PY.BOT("referral|ref")
@PY.PRIVATE
async def kci_referral_command(client, message):
    user_id = int(message.from_user.id)
    await _ensure_wallet(user_id, message.from_user.first_name or "")
    link = await _referral_link(user_id)
    count = await REFERRALS.count_documents({"referrer_id": user_id})
    if not link:
        return await message.reply_text("Username bot belum tersedia.")
    await message.reply_text("<b>🔗 Link Referral KatsuCoinID</b>\n"
        f"<code>{link}</code>\nReferral berhasil: <b>{count}</b>\n"
        f"Reward: <b>+{REFERRAL_REWARD} KCI</b> untuk setiap pengguna baru yang mendaftar lewat link kamu.")


@PY.BOT("dailykci|claimkci")
@PY.PRIVATE
async def kci_daily_reward(client, message: Message):
    user = message.from_user
    user_id = int(user.id)
    await _ensure_wallet(user_id, user.first_name or "")
    if _is_kci_privileged(user_id):
        return await message.reply_text("Akun Owner/Developer memiliki saldo KCI unlimited; reward harian tidak diperlukan.")

    claim_id = f"{user_id}:{_now().date().isoformat()}"
    async with _economy_lock:
        try:
            await DAILY_CLAIMS.insert_one({
                "_id": claim_id,
                "user_id": user_id,
                "amount": DAILY_REWARD,
                "created_at": datetime.now(timezone.utc),
            })
        except DuplicateKeyError:
            return await message.reply_text("🎁 Kamu sudah mengambil reward harian KCI hari ini. Coba lagi besok.")
        await _credit(user_id, DAILY_REWARD)
        await _record("daily_reward", DAILY_REWARD, to_id=user_id)

    balance = await _wallet_balance(user_id)
    await message.reply_text(
        f"🎉 Reward harian berhasil diklaim!\n"
        f"➕ <b>+{_fmt(DAILY_REWARD)} KCI</b>\n"
        f"💰 Saldo sekarang: <b>{_fmt(balance)} KCI</b>"
    )


@PY.BOT("tf")
@PY.PRIVATE
async def kci_transfer(client, message: Message):
    args = (message.text or "").split()
    if len(args) != 3 or not args[1].isdigit() or not args[2].isdigit():
        return await message.reply_text("Format: <code>/tf &lt;user_id&gt; &lt;jumlah_KCI&gt;</code>\nContoh: <code>/tf 123456789 50</code>")

    sender_id = int(message.from_user.id)
    receiver_id = int(args[1])
    amount = int(args[2])
    if amount <= 0:
        return await message.reply_text("Jumlah transfer harus lebih dari 0 KCI.")
    if receiver_id == sender_id:
        return await message.reply_text("Kamu tidak bisa mentransfer KCI ke wallet sendiri.")
    if receiver_id == int(bot.me.id):
        return await message.reply_text("Wallet bot tidak menerima transfer KCI.")

    await _ensure_wallet(sender_id, message.from_user.first_name or "")
    await _ensure_wallet(receiver_id)

    async with _economy_lock:
        sender_privileged = _is_kci_privileged(sender_id)
        receiver_privileged = _is_kci_privileged(receiver_id)
        if receiver_privileged:
            return await message.reply_text("Penerima memiliki saldo KCI unlimited. Transfer ke wallet tersebut tidak diperlukan.")
        if not sender_privileged:
            result = await WALLETS.update_one(
                {"_id": sender_id, "balance": {"$gte": amount}},
                {"$inc": {"balance": -amount}},
            )
            if result.modified_count != 1:
                return await message.reply_text("Saldo KCI kamu tidak mencukupi.")

        credited = False
        try:
            if not receiver_privileged:
                await WALLETS.update_one({"_id": receiver_id}, {"$inc": {"balance": amount}})
                credited = True
            await _record(
                "transfer",
                amount,
                from_id=sender_id,
                to_id=receiver_id,
                detail={"sender_unlimited": sender_privileged, "receiver_unlimited": receiver_privileged},
            )
        except Exception:
            if credited:
                await WALLETS.update_one({"_id": receiver_id}, {"$inc": {"balance": -amount}})
            if not sender_privileged:
                await WALLETS.update_one({"_id": sender_id}, {"$inc": {"balance": amount}})
            raise

    try:
        receiver = await bot.get_users(receiver_id)
        receiver_name = html.escape(receiver.first_name or str(receiver_id))
    except Exception:
        receiver_name = str(receiver_id)

    notified = await _notify(
        receiver_id,
        "💸 <b>Kamu menerima transfer KatsuCoinID!</b>\n"
        f"Dari: <code>{sender_id}</code>\n"
        f"Jumlah: <b>+{_fmt(amount)} KCI</b>\n"
        "Gunakan /kci untuk melihat saldo wallet."
    )
    sender_balance = "∞" if sender_privileged else _fmt(await _wallet_balance(sender_id))
    notice = (
        "✅ <b>Transfer KCI berhasil.</b>\n"
        f"Tujuan: {receiver_name} (<code>{receiver_id}</code>)\n"
        f"Jumlah: <b>{_fmt(amount)} KCI</b>\n"
        f"Saldo kamu: <b>{sender_balance} KCI</b>"
    )
    if not notified:
        notice += "\n\n⚠️ Transfer tercatat, tetapi notifikasi pribadi gagal dikirim. Penerima perlu membuka bot dan menekan /start agar bot dapat mengirim pesan."
    await message.reply_text(notice)


async def purchase_with_kci(user_id: int, tier: str = "premium", months: int = 1) -> str:
    tier = str(tier).lower()
    if tier not in {"premium", "ultra", "upgrade"}:
        raise ValueError("Paket KCI tidak valid.")
    months = int(months)
    if not 1 <= months <= 12:
        raise ValueError("Durasi pembelian harus 1–12 bulan.")
    user_id = int(user_id)
    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    if tier in {"premium", "ultra"} and user_id in ultra_users:
        raise ValueError("Akun kamu sudah Ultra Premium.")
    if tier == "upgrade" and (user_id not in premium_users or user_id in ultra_users):
        raise ValueError("Upgrade KCI hanya tersedia untuk pengguna Premium yang belum Ultra Premium.")
    amount = PACKAGE_KCI[tier] * months
    await _ensure_wallet(user_id)
    async with _economy_lock:
        await _charge(user_id, amount)
        try:
            expiry = await _apply_subscription(user_id, "ultra" if tier in {"ultra", "upgrade"} else "premium", months)
        except Exception:
            if not _is_kci_privileged(user_id):
                await _credit(user_id, amount)
                await _record("purchase_refund", amount, to_id=user_id, detail={"tier": tier, "months": months})
            raise
        await _record("package_purchase" if tier != "upgrade" else "package_upgrade",
            amount, from_id=user_id, detail={"tier": tier, "months": months})
    remaining = "∞" if _is_kci_privileged(user_id) else f"{_fmt(await _wallet_balance(user_id))} KCI"
    return ("✅ <b>Pembelian berhasil menggunakan KCI!</b>\n"
        f"Paket: <b>{PACKAGE_LABEL[tier]}</b>\nDurasi: <b>{months} bulan</b>\n"
        f"Biaya: <b>{_fmt(amount)} KCI</b>\n"
        f"Masa aktif sampai: <b>{expiry.strftime('%d-%m-%Y %H:%M WIB')}</b>\n"
        f"Saldo tersisa: <b>{remaining}</b>")


@PY.BOT("buykci|belikci")
@PY.PRIVATE
async def kci_buy_package(client, message: Message):
    args = (message.text or "").split()
    if len(args) < 2 or args[1].lower() not in {"premium", "ultra"}:
        return await message.reply_text(
            "Format: <code>/buykci premium [bulan]</code> atau <code>/buykci ultra [bulan]</code>\n"
            "Harga: Userbot/Premium 150 KCI/bulan · Ultra 250 KCI/bulan."
        )

    user_id = int(message.from_user.id)
    tier = args[1].lower()
    months = 1
    if len(args) > 2:
        if not args[2].isdigit():
            return await message.reply_text("Jumlah bulan harus berupa angka.")
        months = int(args[2])
    if not 1 <= months <= 12:
        return await message.reply_text("Durasi pembelian harus 1–12 bulan.")

    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    if tier == "premium" and user_id in ultra_users:
        return await message.reply_text("Akun kamu sudah Ultra Premium. Gunakan /upgradekci hanya jika masih Premium.")
    if tier == "ultra" and user_id in ultra_users:
        return await message.reply_text("Akun kamu sudah Ultra Premium.")

    amount = PACKAGE_KCI[tier] * months
    await _ensure_wallet(user_id, message.from_user.first_name or "")
    async with _economy_lock:
        try:
            await _charge(user_id, amount)
        except ValueError as error:
            return await message.reply_text(str(error))
        try:
            expiry = await _apply_subscription(user_id, tier, months)
        except Exception:
            if not _is_kci_privileged(user_id):
                await _credit(user_id, amount)
                await _record("purchase_refund", amount, to_id=user_id, detail={"tier": tier, "months": months})
            raise
        try:
            await _record("package_purchase", amount, from_id=user_id, detail={"tier": tier, "months": months})
        except Exception as error:
            # Do not refund after the package has already been activated.
            print(f"[KATSUCOINID] Paket aktif tetapi ledger gagal dicatat untuk {user_id}: {error}")

    await message.reply_text(
        "✅ <b>Pembelian berhasil menggunakan KCI!</b>\n"
        f"Paket: <b>{PACKAGE_LABEL[tier]}</b>\n"
        f"Durasi: <b>{months} bulan</b>\n"
        f"Biaya: <b>{_fmt(amount)} KCI</b>\n"
        f"Masa aktif sampai: <b>{expiry.strftime('%d-%m-%Y %H:%M WIB')}</b>\n"
        f"Saldo tersisa: <b>{'∞' if _is_kci_privileged(user_id) else _fmt(await _wallet_balance(user_id))} KCI</b>"
    )


@PY.BOT("upgradekci|upgradecoin")
@PY.PRIVATE
async def kci_upgrade_package(client, message: Message):
    args = (message.text or "").split()
    user_id = int(message.from_user.id)
    months = 1
    if len(args) > 1:
        if not args[1].isdigit():
            return await message.reply_text("Format: <code>/upgradekci [bulan]</code>")
        months = int(args[1])
    if not 1 <= months <= 12:
        return await message.reply_text("Durasi upgrade harus 1–12 bulan.")

    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    if user_id not in premium_users or user_id in ultra_users:
        return await message.reply_text("Upgrade KCI hanya tersedia untuk pengguna Premium yang belum Ultra Premium.")

    amount = PACKAGE_KCI["upgrade"] * months
    await _ensure_wallet(user_id, message.from_user.first_name or "")
    async with _economy_lock:
        try:
            await _charge(user_id, amount)
        except ValueError as error:
            return await message.reply_text(str(error))
        try:
            expiry = await _apply_subscription(user_id, "ultra", months)
        except Exception:
            if not _is_kci_privileged(user_id):
                await _credit(user_id, amount)
                await _record("purchase_refund", amount, to_id=user_id, detail={"tier": "ultra", "months": months})
            raise
        try:
            await _record("package_upgrade", amount, from_id=user_id, detail={"tier": "ultra", "months": months})
        except Exception as error:
            # Do not refund after the upgrade has already been activated.
            print(f"[KATSUCOINID] Upgrade aktif tetapi ledger gagal dicatat untuk {user_id}: {error}")

    await message.reply_text(
        "🚀 <b>Upgrade ke Ultra Premium berhasil!</b>\n"
        f"Durasi tambahan: <b>{months} bulan</b>\n"
        f"Biaya: <b>{_fmt(amount)} KCI</b>\n"
        f"Masa aktif sampai: <b>{expiry.strftime('%d-%m-%Y %H:%M WIB')}</b>\n"
        f"Saldo tersisa: <b>{'∞' if _is_kci_privileged(user_id) else _fmt(await _wallet_balance(user_id))} KCI</b>"
    )


@PY.BOT("kciaward|rewardkci")
@PY.PRIVATE
async def kci_admin_award(client, message: Message):
    actor_id = int(message.from_user.id)
    if not _is_kci_privileged(actor_id):
        return await message.reply_text("Perintah ini hanya untuk Owner dan Developer.")
    args = (message.text or "").split(maxsplit=3)
    if len(args) < 3 or not args[1].isdigit() or not args[2].isdigit():
        return await message.reply_text("Format: <code>/kciaward &lt;user_id&gt; &lt;jumlah&gt; [alasan]</code>")
    target_id = int(args[1])
    amount = int(args[2])
    reason = args[3] if len(args) > 3 else "Reward dari pengelola"
    if amount <= 0:
        return await message.reply_text("Jumlah reward harus lebih dari 0 KCI.")
    await _ensure_wallet(target_id)
    await _credit(target_id, amount)
    await _record("admin_reward", amount, from_id=actor_id, to_id=target_id, detail={"reason": reason[:200]})
    await message.reply_text(f"✅ Berhasil memberikan <b>{_fmt(amount)} KCI</b> kepada <code>{target_id}</code>.\nAlasan: {html.escape(reason)}")
    await _notify(target_id, f"🎁 <b>Kamu menerima reward KatsuCoinID!</b>\nJumlah: <b>+{_fmt(amount)} KCI</b>\nAlasan: {html.escape(reason)}")


@PY.BOT("kcitx|kcihistory")
@PY.PRIVATE
async def kci_history(client, message: Message):
    user_id = int(message.from_user.id)
    cursor = TRANSACTIONS.find({"$or": [{"from_id": user_id}, {"to_id": user_id}]}).sort("created_at", -1).limit(10)
    rows = [row async for row in cursor]
    if not rows:
        return await message.reply_text("Belum ada riwayat transaksi KCI.")
    lines = ["<b>📜 Riwayat KatsuCoinID (10 terbaru)</b>"]
    for row in rows:
        kind = html.escape(str(row.get("type", "transaction")))
        amount = _fmt(row.get("amount", 0))
        when = row.get("created_at")
        if isinstance(when, datetime):
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            date_text = when.astimezone(JAKARTA).strftime("%d-%m-%Y %H:%M")
        else:
            date_text = "-"
        direction = "Masuk" if row.get("to_id") == user_id else "Keluar"
        lines.append(f"• {date_text} · {kind} · {direction} · <b>{amount} KCI</b>")
    await message.reply_text("\n".join(lines))


print("[KATSUCOINID] Modul ekonomi KCI berhasil dimuat.")
