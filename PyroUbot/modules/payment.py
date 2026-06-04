import asyncio
from datetime import datetime

from dateutil.relativedelta import relativedelta
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pytz import timezone as pytz_timezone

from PyroUbot import *

CONFIRM_PAYMENT = []
PAYMENT_TIER = {}
PAYMENT_MONTH = {}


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


@PY.CALLBACK("^confirm")
async def _(client, callback_query):
    user_id = int(callback_query.from_user.id)
    full_name = f"{callback_query.from_user.first_name} {callback_query.from_user.last_name or ''}"
    get = await bot.get_users(user_id)
    CONFIRM_PAYMENT.append(get.id)
    try:
        await callback_query.message.delete()
        pesan = await bot.ask(
            user_id,
            f"""
<blockquote><b>SILAHKAN MELAKUKAN PEMBAYARAN KE NOMOR DANA OWNER</b>           

DANA : ||HUB. OWNER||

<b>💬 sɪʟᴀʜᴋᴀɴ ᴋɪʀɪᴍᴋᴀɴ ʙᴜᴋᴛɪ sᴄʀᴇᴇɴsʜᴏᴛ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ: {full_name}</b></blockquote>
""",
            timeout=300,
        )
    except asyncio.TimeoutError as out:
        return await bot.send_message(get.id, "ᴘᴇᴍʙᴀᴛᴀʟᴀɴ ᴏᴛᴏᴍᴀᴛɪs")
    if get.id in CONFIRM_PAYMENT:
        if not pesan.photo:
            CONFIRM_PAYMENT.remove(get.id)
            buttons = [[InlineKeyboardButton("✅ ᴋᴏɴꜰɪʀᴍᴀsɪ", callback_data="confirm")]]
            return await bot.send_message(
                user_id,
                """
<blockquote><b>❌ ᴛɪᴅᴀᴋ ᴅᴀᴘᴀᴛ ᴅɪᴘʀᴏsᴇs</b>

<b>💬 ʜᴀʀᴀᴘ ᴋɪʀɪᴍᴋᴀɴ sᴄʀᴇᴇɴsʜᴏᴛ ʙᴜᴋᴛɪ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ ʏᴀɴɢ ᴠᴀʟɪᴅ</b>

<b>✅ sɪʟᴀʜᴋᴀɴ ᴋᴏɴꜰɪʀᴍᴀsɪ ᴜʟᴀɴɢ ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ</b></blockquote>
""",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        elif pesan.photo:
            payment_tier = PAYMENT_TIER.get(get.id, "premium")
            months = PAYMENT_MONTH.get(get.id, 1)
            default_price = 25 if payment_tier == "ultra" else 20
            await create_owner_invoice(get.id, payment_tier, months, default_price * months, OWNER_ID)
            await add_owner_audit(get.id, "payment_submitted", get.id, {"tier": payment_tier, "months": months})
            buttons = BTN.ADD_EXP(get.id, payment_tier)
            caption_note = "\n\n<b>🧾 Notifikasi Owner:</b> pembayaran regular premium."
            if payment_tier == "ultra":
                caption_note = "\n\n<b>🧾 Notifikasi Owner:</b> pembayaran ultra owner."
            await pesan.copy(
                OWNER_ID,
                caption=(pesan.caption or "") + caption_note,
                reply_markup=buttons,
            )
            CONFIRM_PAYMENT.remove(get.id)
            buttons = [
                [InlineKeyboardButton("📞 ᴏᴡɴᴇʀ", url="https://t.me/ibradecode")]
            ]
            return await bot.send_message(
                user_id,
                f"""
<blockquote><b>💬 ʙᴀɪᴋ {full_name} sɪʟᴀʜᴋᴀɴ ᴅɪᴛᴜɴɢɢᴜ ᴅᴀɴ ᴊᴀɴɢᴀɴ sᴘᴀᴍ ʏᴀ</b>

<b>🏦 ᴘᴇᴍʙᴀʏᴀʀᴀɴ ᴀɴᴅᴀ ᴀᴋᴀɴ ᴅɪᴋᴏɴꜰɪʀᴍᴀsɪ sᴇᴛᴇʟᴀʜ 1-2 ᴊᴀᴍ ᴋᴇʀᴊᴀ</b></blockquote>
""",
                reply_markup=InlineKeyboardMarkup(buttons),
            )


@PY.CALLBACK("^(kurang|tambah)")
async def _(client, callback_query):
    data = callback_query.data.split()
    if len(data) < 2 or not data[1].isdigit():
        return await callback_query.answer("Data bulan tidak valid.", show_alert=True)

    bulan = int(data[1])
    harga = 20
    query = data[0]
    PAYMENT_TIER[callback_query.from_user.id] = "premium"
    PAYMENT_MONTH[callback_query.from_user.id] = bulan
    try:
        if query == "kurang" and bulan > 1:
            bulan -= 1
        elif query == "tambah" and bulan < 12:
            bulan += 1
        total_harga = harga * bulan
        PAYMENT_MONTH[callback_query.from_user.id] = bulan
        buttons = BTN.PLUS_MINUS(bulan, callback_query.from_user.id)
        await callback_query.message.edit_text(
            await MSG.TEXT_PAYMENT(harga, total_harga, bulan),
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception as error:
        return await callback_query.answer(f"Gagal memperbarui bulan: {error}", show_alert=True)




@PY.CALLBACK("^(ultra_kurang|ultra_tambah)")
async def _(client, callback_query):
    data = callback_query.data.split()
    if len(data) < 2 or not data[1].isdigit():
        return await callback_query.answer("Data bulan tidak valid.", show_alert=True)

    bulan = int(data[1])
    harga = 25
    query = data[0]
    PAYMENT_TIER[callback_query.from_user.id] = "ultra"
    PAYMENT_MONTH[callback_query.from_user.id] = bulan
    try:
        if query == "ultra_kurang" and bulan > 1:
            bulan -= 1
        elif query == "ultra_tambah" and bulan < 12:
            bulan += 1
        total_harga = harga * bulan
        PAYMENT_MONTH[callback_query.from_user.id] = bulan
        buttons = BTN.PLUS_MINUS(bulan, callback_query.from_user.id, callback_prefix="ultra_")
        await callback_query.message.edit_text(
            await MSG.TEXT_PAYMENT(harga, total_harga, bulan)
            + "\n\n<b>🚀 Paket Ultra Premium aktif: gunakan tombol -1 / +1 untuk atur jumlah bulan secara otomatis.</b>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception as error:
        return await callback_query.answer(f"Gagal memperbarui bulan: {error}", show_alert=True)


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
        buttons = [[InlineKeyboardButton("🔥 ʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ 🔥", callback_data="buat_ubot")]]
        try:
            if is_ultra:
                await bot.send_message(
                    get_user.id,
                    "⚡️ <b>Pembelian/Peningakatan Ultra Premium Berhasil</b>\n\n"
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
                "ultra",
                months,
                25 * months,
                callback_query.from_user.id,
                status="paid",
            )
            await add_owner_audit(
                callback_query.from_user.id,
                "payment_approved",
                get_user.id,
                {"tier": "ultra", "months": months, "invoice_id": invoice_id},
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
            "premium",
            months,
            20 * months,
            callback_query.from_user.id,
            status="paid",
        )
        await add_owner_audit(
            callback_query.from_user.id,
            "payment_approved",
            get_user.id,
            {"tier": "premium", "months": months, "invoice_id": invoice_id},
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
        buttons = [
            [
                InlineKeyboardButton(
                    "💳 ʟᴀᴋᴜᴋᴀɴ ᴘᴇᴍʙᴀʏᴀʀᴀɴ 💳", callback_data="bayar_dulu"
                )
            ],
        ]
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
