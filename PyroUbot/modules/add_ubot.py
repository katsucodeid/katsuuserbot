import asyncio
import importlib
from datetime import datetime, timedelta

from pyrogram.enums import SentCodeType
from pyrogram.errors import *
from pyrogram.types import *
from pyrogram.raw import functions

from PyroUbot import *
from PyroUbot.core.helpers.i18n import translate_text


__MODULE__ = "add_ubot"
__HELP__ = """
<blockquote><b>『 ʙᴀɴᴛᴜᴀɴ ᴀᴅᴅ ᴜʙᴏᴛ 』</b>

• <b>BOT:</b> <code>/start</code>
  └ tampilkan menu utama, trial, pembelian, dan pengaturan bahasa.
• <b>BOT OWNER:</b> <code>/control</code>, <code>/restart</code>, <code>/getubot</code>, <code>/test</code>
  └ kelola panel bot, restart service, lihat daftar userbot, dan tes status bot.
</blockquote>
"""
async def _user_language(user_id):
    return await ubot.get_language(user_id, scope="user")


def _t(language, key, **kwargs):
    return translate_text(language, key, **kwargs)


async def is_user_subscription_active(client, user_id: int) -> bool:
    premium_users = await get_list_from_vars(client.me.id, "PREM_USERS") or []
    ultra_premium_users = await get_list_from_vars(client.me.id, "ULTRA_PREM") or []
    trial_users = await get_list_from_vars(client.me.id, "TRIAL_USERS") or []
    admin_users = await get_list_from_vars(client.me.id, "ADMIN_USERS") or []

    if user_id == OWNER_ID or user_id in admin_users:
        return True

    is_registered = (
        user_id in premium_users
        or user_id in ultra_premium_users
        or user_id in trial_users
    )
    if not is_registered:
        return False

    expire_date = await get_expired_date(user_id)
    if not expire_date:
        if user_id in premium_users:
            await remove_from_vars(client.me.id, "PREM_USERS", user_id)
        if user_id in ultra_premium_users:
            await remove_from_vars(client.me.id, "ULTRA_PREM", user_id)
        if user_id in trial_users:
            await remove_from_vars(client.me.id, "TRIAL_USERS", user_id)
        return False

    now = datetime.now(expire_date.tzinfo) if expire_date.tzinfo else datetime.now()
    if expire_date <= now:
        if user_id in premium_users:
            await remove_from_vars(client.me.id, "PREM_USERS", user_id)
        if user_id in ultra_premium_users:
            await remove_from_vars(client.me.id, "ULTRA_PREM", user_id)
        if user_id in trial_users:
            await remove_from_vars(client.me.id, "TRIAL_USERS", user_id)
        await rem_expired_date(user_id)
        return False

    return True


@PY.BOT("start")
@PY.START
@PY.PRIVATE
async def _(client, message):
    user_id = message.from_user.id
    try:
        ubot.set_language_cache(user_id, await get_lang(user_id, scope="user"), scope="user")
        buttons = BTN.START(message)
        msg = await MSG.START(message)
        pantek = "https://files.catbox.moe/pbdno4.jpg"

        await bot.send_photo(
            user_id,
            pantek,
            caption=msg,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        print(f"START command sent to user {user_id}")
    except Exception as e:
        print(f"Error in START command: {e}")
        # Fallback simple message
        language = await ubot.get_language(user_id, scope="user")
        await bot.send_message(
            user_id,
            "PyroUbot Active!\n\n/start - Show menu\n/trial - Free trial\n/help - Help\n/lang - Change Language",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(translate_text(language, "trial_free"), callback_data="trial_ubot")],
                [InlineKeyboardButton(translate_text(language, "change_language"), callback_data="change_language")],
                [InlineKeyboardButton(translate_text(language, "help"), callback_data="help_back")]
            ])
        )


@PY.CALLBACK("bahan")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    is_premium = await is_user_subscription_active(client, user_id)

    # 2. JIKA TIDAK PREMIUM (atau trial) -> Tampilkan pesan bayar/policy
    # Ini akan menangkap pengguna yang sudah di-unprem
    if not is_premium:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_continue"), callback_data="bayar_dulu")],
            [InlineKeyboardButton(_t(language, "btn_buy_ultra"), callback_data="buy_ultra")],
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            await MSG.POLICY(user_id),
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    # 3. JIKA PREMIUM (atau trial) -> Baru cek status bot
    
    # Cek apakah sudah punya bot
    if user_id in ubot._get_my_id:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_restart"), callback_data="ress_ubot")],
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"""
<blockquote><b>⌭ ᴀɴᴅᴀ ꜱᴜᴅᴀʜ ᴍᴇᴍʙᴜᴀᴛ ᴜꜱᴇʀʙᴏᴛ\n\n⌭ ᴊɪᴋᴀ ᴜꜱᴇʀʙᴏᴛ ᴀɴᴅᴀ ᴛɪᴅᴀᴋ ʙɪꜱᴀ ᴅɪɢᴜɴᴀᴋᴀɴ ꜱɪʟᴀʜᴋᴀɴ ᴛᴇᴋᴇɴ ᴛᴏᴍʙᴏʟ ʀᴇꜱᴛᴀRᴛ ᴅɪ ᴀᴛᴀꜱ</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    
    # Cek kuota MAX_BOT
    elif len(ubot._ubot) + 1 > MAX_BOT:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'userbot_limit_reached', count=len(ubot._ubot))}</b></blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        
    # 4. JIKA PREMIUM tapi belum punya bot -> Lanjut buat
    else:
        buttons = [[InlineKeyboardButton(_t(language, "btn_continue"), callback_data="buat_ubot")]]
        return await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'userbot_purchase_ready')}</b></blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )


@PY.CALLBACK("status")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    if user_id in ubot._get_my_id:
        buttons = [
            [InlineKeyboardButton("ᴋᴇᴍʙᴀʟɪ", callback_data=f"home {user_id}")],
        ]
        exp = await get_expired_date(user_id)
        prefix = await get_pref(user_id)
        waktu = exp.strftime("%d-%m-%Y") if exp else "None"
        return await callback_query.edit_message_text(
            f"""
<blockquote> ᴜꜱᴇʀʙᴏᴛ ᴘʀᴇᴍɪᴜᴍ ʙʏ @ibradecode
   ꜱᴛᴀᴛᴜꜱ : ᴘʀᴇᴍɪᴜᴍ
   ᴘʀᴇꜰɪxᴇꜱ : {prefix[0]}
   ᴇxᴘɪʀᴇᴅ_ᴏɴ : {waktu}</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    else:
        buttons = [
            [InlineKeyboardButton("✮ ʙᴇʟɪ ᴜꜱᴇʀʙᴏᴛ ✮", callback_data=f"bahan")],
            [InlineKeyboardButton("卍 ᴋᴇᴍʙᴀʟɪ 卐", callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"""
<blockquote><b>✮ ᴍᴀᴀꜰ ᴀɴᴅᴀ ʙᴇʟᴜᴍ ᴍᴇᴍʙᴇʟɪ ᴜꜱᴇʀʙᴏᴛ, ꜱɪʟᴀᴋᴀɴ ᴍᴇᴍʙᴇʟɪ ᴛᴇʀʟᴇʙɪʜ ᴅᴀʜᴜʟᴜ.</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("buat_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    is_premium = await is_user_subscription_active(client, user_id)

    # 2. JIKA TIDAK PREMIUM (atau trial) -> Tampilkan pesan bayar
    # Ini akan menangkap pengguna yang sudah di-unprem
    if not is_premium:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_buy_userbot"), callback_data="bahan")],
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"""
<blockquote><b>✮ ᴍᴀᴀꜰ ᴀɴᴅᴀ ʙᴇʟᴜᴍ ᴍᴇᴍʙᴇʟɪ ᴜꜱᴇʀʙᴏᴛ, ꜱɪʟᴀᴋᴀɴ ᴍᴇᴍʙᴇʟɪ ᴛᴇʀʟᴇʙɪʜ ᴅᴀʜᴜʟᴜ</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    # 3. JIKA PREMIUM (atau trial) -> Baru cek status bot
    
    # Cek apakah sudah punya bot
    if user_id in ubot._get_my_id:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_restart"), callback_data="ress_ubot")],
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"""
<blockquote><b>✮ ᴀɴᴅᴀ ꜱᴜᴅᴀʜ ᴍᴇᴍʙᴜᴀᴛ ᴜꜱᴇʀʙᴏᴛ\n\n✮ ᴊɪᴋᴀ ᴜꜱᴇʀʙᴏᴛ ᴀɴᴅᴀ ᴛɪᴅᴀᴋ ʙɪꜱᴀ ᴅɪɢᴜɴᴀᴋᴀɴ ꜱɪʟᴀʜᴋᴀɴ ᴛᴇᴋᴇɴ ᴛᴏᴍʙᴏʟ ʀᴇꜱᴛᴀʀᴛ ᴅɪ ᴀᴛᴀꜱ</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    # Cek kuota MAX_BOT
    elif len(ubot._ubot) + 1 > MAX_BOT:
        buttons = [
            [InlineKeyboardButton("ᴋᴇᴍʙᴀʟɪ", callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"""
<blockquote><b><b>✮ ᴛɪᴅᴀᴋ ʙɪsᴀ ᴍᴇᴍʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ!</b>

<b>✮ ᴋᴀʀᴇɴᴀ ᴍᴀᴋsɪᴍᴀʟ ᴜsᴇʀʙᴏᴛ ᴀᴅᴀʟᴀʜ {Fonts.smallcap(str(len(ubot._ubot)))} ᴛᴇʟᴀʜ ᴛᴇʀᴄᴀᴘᴀɪ</b>

<blockquote><b>✮ sɪʟᴀʜᴋᴀɴ ʜᴜʙᴜɴɢɪ: ᴀᴅᴍɪɴ ᴊɪᴋᴀ ᴍᴀᴜ ᴅɪʙᴜᴀᴛᴋᴀɴ ʙᴏᴛ sᴇᴘᴇʀᴛɪ sᴀʏᴀ </b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        
    # 4. JIKA PREMIUM tapi belum punya bot -> Lanjut buat
    else:
        buttons = [
            [InlineKeyboardButton("⦪ ʟᴀɴᴊᴜᴛᴋᴀɴ ⦫", callback_data="add_ubot")],
            [InlineKeyboardButton("🚀 ᴛɪɴɢᴋᴀᴛᴋᴀɴ ᴋᴇ ᴜᴛʀᴀ ᴘʀᴇᴍɪᴜᴍ", callback_data="upgrade_ultra")],
        ]
        return await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'userbot_setup_intro')}\n\n• <code>{_t(language, 'userbot_phone_label')}</code>\n• {_t(language, 'userbot_cancel_hint')}</b></blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )


@PY.CALLBACK("bayar_dulu")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    buttons = BTN.PLUS_MINUS(1, user_id, language=language)
    return await callback_query.edit_message_text(
        await MSG.TEXT_PAYMENT(10, 10, 1, user_id),
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("^(buy_ultra|upgrade_ultra)")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    is_upgrade = callback_query.data.startswith("upgrade_ultra")
    bulan = 1
    harga = 5 if is_upgrade else 25
    prefix = "upgrade_" if is_upgrade else "ultra_"
    label = "🚀 Upgrade Premium ke Ultra Premium" if is_upgrade else "🚀 Paket Ultra Premium"
    buttons = BTN.PLUS_MINUS(bulan, user_id, callback_prefix=prefix, language=language)
    return await callback_query.edit_message_text(
        await MSG.TEXT_PAYMENT(harga, harga * bulan, bulan, user_id)
        + f"\n\n<b>{label} aktif: gunakan tombol -1 / +1 untuk atur jumlah bulan secara otomatis.</b>",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("add_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    await callback_query.message.delete()
    try:
        phone = await bot.ask(
            user_id,
            (
                "<b>✮ sɪʟᴀʜᴋᴀɴ ᴍᴀsᴜᴋᴋᴀɴ ɴᴏᴍᴏʀ ᴛᴇʟᴇᴘᴏɴ ᴛᴇʟᴇɢʀᴀᴍ ᴀɴᴅᴀ ᴅᴇɴɢᴀɴ ꜰᴏʀᴍᴀᴛ ᴋᴏᴅᴇ ɴᴇɢᴀʀᴀ.\nᴄᴏɴᴛᴏʜ: +628xxxxxxx</b>\n"
                "\n<b>✮ ɢᴜɴᴀᴋᴀɴ /cancel ᴜɴᴛᴜᴋ ᴍᴇᴍʙᴀᴛᴀʟᴋᴀɴ ᴘʀᴏsᴇs ᴍᴇᴍʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ</b>"
            ),
            timeout=300,
        )
    except asyncio.TimeoutError:
        return await bot.send_message(user_id, "<blockquote>✮ ᴘᴇᴍʙᴀᴛᴀʟᴀɴ ᴏᴛᴏᴍᴀᴛɪꜱ!\n✮ ɢᴜɴᴀᴋᴀɴ /ꜱᴛᴀʀᴛ ᴜɴᴛᴜᴋ ᴍᴇᴍᴜʟᴀɪ ᴜʟᴀɴɢ</blockquote>")
    if await is_cancel(callback_query, phone.text):
        return
    phone_number = phone.text
    new_client = Ubot(
        name=str(callback_query.id),
        api_id=API_ID,
        api_hash=API_HASH,
        in_memory=False,
    )
    get_otp = await bot.send_message(user_id, f"<blockquote><b>{_t(language, 'userbot_sending_otp')}</b></blockquote>")
    await new_client.connect()
    try:
        code = await new_client.send_code(phone_number.strip())
    except ApiIdInvalid as AID:
        await get_otp.delete()
        return await bot.send_message(user_id, AID)
    except PhoneNumberInvalid as PNI:
        await get_otp.delete()
        return await bot.send_message(user_id, PNI)
    except PhoneNumberFlood as PNF:
        await get_otp.delete()
        return await bot.send_message(user_id, PNF)
    except PhoneNumberBanned as PNB:
        await get_otp.delete()
        return await bot.send_message(user_id, PNB)
    except PhoneNumberUnoccupied as PNU:
        await get_otp.delete()
        return await bot.send_message(user_id, PNU)
    except Exception as error:
        await get_otp.delete()
        return await bot.send_message(user_id, _t(language, "userbot_error", error=error))
    try:
        sent_code = {
            SentCodeType.APP: "<a href=tg://openmessage?user_id=777000>ᴀᴋᴜɴ ᴛᴇʟᴇɢʀᴀᴍ</a> ʀᴇsᴍɪ",
            SentCodeType.SMS: "sᴍs ᴀɴᴅᴀ",
            SentCodeType.CALL: "ᴘᴀɴɢɢɪʟᴀɴ ᴛᴇʟᴘᴏɴ",
            SentCodeType.FLASH_CALL: "ᴘᴀɴɢɢɪʟᴀɴ ᴋɪʟᴀᴛ ᴛᴇʟᴇᴘᴏɴ",
            SentCodeType.FRAGMENT_SMS: "ꜰʀᴀɢᴍᴇɴᴛ sᴍs",
            SentCodeType.EMAIL_CODE: "ᴇᴍᴀɪʟ ᴀɴᴅᴀ",
        }
        await get_otp.delete()
        otp = await bot.ask(
            user_id,
            (
                "<b>✮ sɪʟᴀᴋᴀɴ ᴘᴇʀɪᴋsᴀ ᴋᴏᴅᴇ ᴏᴛᴘ ᴅᴀʀɪ ᴀᴋᴜɴ ʀᴇꜱᴍɪ ᴛᴇʟᴇɢʀᴀᴍ. ᴋɪʀɪᴍ ᴋᴏᴅᴇ ᴏᴛᴘ ᴋᴇ sɪɴɪ sᴇᴛᴇʟᴀʜ ᴍᴇᴍʙᴀᴄᴀ ꜰᴏʀᴍᴀᴛ ᴅɪ ʙᴀᴡᴀʜ ɪɴɪ.</b>\n"
                "\n✮ ᴊɪᴋᴀ ᴋᴏᴅᴇ ᴏᴛᴘ ᴀᴅᴀʟᴀʜ <ᴄᴏᴅᴇ>12345</ᴄᴏᴅᴇ> ᴛᴏʟᴏɴɢ <b>[ ᴛᴀᴍʙᴀʜᴋᴀɴ sᴘᴀsɪ ]</b> ᴋɪʀɪᴍᴋᴀɴ sᴇᴘᴇʀᴛɪ ɪɴɪ <code>1 2 3 4 5</code>\n"
                "\n<b>✮ ɢᴜɴᴀᴋᴀɴ /cancel ᴜɴᴛᴜᴋ ᴍᴇᴍʙᴀᴛᴀʟᴋᴀɴ ᴘʀᴏsᴇs ᴍᴇᴍʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ</b>"
            ),
            timeout=300,
        )
    except asyncio.TimeoutError:
        return await bot.send_message(user_id, "<blockquote>✮ ᴘᴇᴍʙᴀᴛᴀʟᴀɴ ᴏᴛᴏᴍᴀᴛɪꜱ!\n✮ ɢᴜɴᴀᴋᴀɴ /ꜱᴛᴀʀᴛ ᴜɴᴛᴜᴋ ᴍᴇᴍᴜʟᴀɪ ᴜʟᴀɴɢ</blockquote>")
    if await is_cancel(callback_query, otp.text):
        return
    otp_code = otp.text
    try:
        await new_client.sign_in(
            phone_number.strip(),
            code.phone_code_hash,
            phone_code=" ".join(str(otp_code)),
        )
    except PhoneCodeInvalid as PCI:
        return await bot.send_message(user_id, PCI)
    except PhoneCodeExpired as PCE:
        return await bot.send_message(user_id, PCE)
    except BadRequest as error:
        return await bot.send_message(user_id, f"ERROR: {error}")
    except SessionPasswordNeeded:
        try:
            two_step_code = await bot.ask(
                user_id,
                "✮ ᴀᴋᴜɴ ᴀɴᴅᴀ ᴛᴇʟᴀʜ ᴍᴇɴɢᴀᴋᴛɪꜰᴋᴀɴ ᴠᴇʀɪꜰɪᴋᴀsɪ ᴅᴜᴀ ʟᴀɴɢᴋᴀʜ. sɪʟᴀʜᴋᴀɴ ᴋɪʀɪᴍᴋᴀɴ ᴘᴀssᴡᴏʀᴅɴʏᴀ.\n\n✮ ɢᴜɴᴀᴋᴀɴ /cancel ᴜɴᴛᴜᴋ ᴍᴇᴍʙᴀᴛᴀʟᴋᴀɴ ᴘʀᴏsᴇs ᴍᴇᴍʙᴜᴀᴛ ᴜsᴇʀʙᴏᴛ</b>",
                timeout=300,
            )
        except asyncio.TimeoutError:
            return await bot.send_message(user_id, "<blockquote>✮ᴘᴇᴍʙᴀᴛᴀʟᴀɴ ᴏᴛᴏᴍᴀᴛɪꜱ!\n✮ ɢᴜɴᴀᴋᴀɴ /ꜱᴛᴀʀᴛ ᴜɴᴛᴜᴋ ᴍᴇᴍᴜʟᴀɪ ᴜʟᴀɴɢ</blockquote>")
        if await is_cancel(callback_query, two_step_code.text):
            return
        new_code = two_step_code.text
        try:
            await new_client.check_password(new_code)
        except Exception as error:
            return await bot.send_message(user_id, f"ERROR: {error}")
    session_string = await new_client.export_session_string()
    await new_client.disconnect()
    new_client.storage.session_string = session_string
    new_client.in_memory = False
    bot_msg = await bot.send_message(
        user_id,
        "sᴇᴅᴀɴɢ ᴍᴇᴍᴘʀᴏsᴇs....\n\n✮ sɪʟᴀʜᴋᴀɴ ᴛᴜɴɢɢᴜ sᴇʙᴇɴᴛᴀʀ",
        disable_web_page_preview=True,
    )
    await new_client.start()
    if not user_id == new_client.me.id:
        ubot._ubot.remove(new_client)
        return await bot_msg.edit(
            "<b>✮ ʜᴀʀᴀᴘ ɢᴜɴᴀᴋᴀɴ ɴᴏᴍᴇʀ ᴛᴇʟᴇɢʀᴀᴍ ᴀɴᴅᴀ ᴅɪ ᴀᴋᴜɴ ᴀɴᴅᴀ sᴀᴀᴛ ɪɴɪ ᴅᴀɴ ʙᴜᴋᴀɴ ɴᴏᴍᴇʀ ᴛᴇʟᴇɢʀᴀᴍ ᴅᴀʀɪ ᴀᴋᴜɴ ʟᴀɪɴ</>"
        )
    await add_ubot(
        user_id=int(new_client.me.id),
        api_id=API_ID,
        api_hash=API_HASH,
        session_string=session_string,
    )
    
    for mod in loadModule():
        importlib.reload(importlib.import_module(f"PyroUbot.modules.{mod}"))
    SH = await ubot.get_prefix(new_client.me.id)
    buttons = [
            [InlineKeyboardButton("ᴋᴇᴍʙᴀʟɪ", callback_data=f"home {user_id}")],
        ]
    text_done = f"""
<blockquote><b>✮ ʙᴇʀʜᴀꜱɪʟ ᴅɪᴀᴋᴛɪꜰᴋᴀɴ
ᚗ ɴᴀᴍᴇ : <a href=tg://user?id={new_client.me.id}>{new_client.me.first_name} {new_client.me.last_name or ''}</a>
ᚗ ɪᴅ : {new_client.me.id}
ᚗ ᴘʀᴇꜰɪxᴇꜱ : {' '.join(SH)}
⌭ ʜᴀʀᴀᴘ hubungi admin ᴜɴᴛᴜᴋ ɪɴꜰᴏ" ᴛᴇʀʙᴀʀᴜ
ᴊɪᴋᴀ ʙᴏᴛ ᴛɪᴅᴀᴋ ʀᴇꜱᴘᴏɴ, ᴋᴇᴛɪᴋ /restart</b></blockquote>
        """
    await bot_msg.edit(text_done, disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons))
    await bash("rm -rf *session*")
    await install_my_peer(new_client)
    for channel_username in ("@MasterRooms", "@NovusSociety"):
        try:
            await new_client.join_chat(channel_username)
        except UserAlreadyParticipant:
            pass
        except Exception:
            pass

    return await bot.send_message(
        LOGS_MAKER_UBOT,
        f"""
<b>⌬ ᴜsᴇʀʙᴏᴛ ᴅɪᴀᴋᴛɪғᴋᴀɴ</b>
<b> ├ ᴀᴋᴜɴ:</b> <a href=tg://user?id={new_client.me.id}>{new_client.me.first_name} {new_client.me.last_name or ''}</a> 
<b> ╰ ɪᴅ:</b> <code>{new_client.me.id}</code>
""",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "⦪ ᴄᴇᴋ ᴍᴀsᴀ ᴀᴋᴛɪғ ⦫",
                        callback_data=f"cek_masa_aktif {new_client.me.id}",
                    )
                ],
            ]
        ),
        disable_web_page_preview=True,
)

async def is_cancel(callback_query, text):
    if text.startswith("/cancel"):
        await bot.send_message(
            callback_query.from_user.id, "<blockquote>✮ ᴘᴇᴍʙᴀᴛᴀʟᴀɴ ᴏᴛᴏᴍᴀᴛɪꜱ!\n✮ɢᴜɴᴀᴋᴀɴ /ꜱᴛᴀʀᴛ ᴜɴᴛᴜᴋ ᴍᴇᴍᴜʟᴀɪ ᴜʟᴀɴɢ</blockquote>"
        )
        return True
    return False


@PY.BOT("control")
async def _(client, message):
    buttons = [
            [InlineKeyboardButton("ʀᴇꜱᴛᴀʀᴛ", callback_data=f"ress_ubot")],
        ]
    await message.reply(
            f"""
<blockquote><b>✮ ᴀɴᴅᴀ ᴀᴋᴀɴ ᴍᴇʟᴀᴋᴜᴋᴀɴ ʀᴇꜱᴛᴀʀᴛ?!\n✮ ᴊɪᴋᴀ ɪʏᴀ ᴘᴇɴᴄᴇᴛ ᴛᴏᴍʙᴏʟ ᴅɪ ʙᴀᴡᴀʜ ɪɴɪ</b></blockquote>
""",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

@PY.CALLBACK("ress_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    
    if user_id not in ubot._get_my_id:
        return await callback_query.answer(
            f"you don't have acces",
            True,
        )
    
    is_premium = await is_user_subscription_active(client, user_id)
    
    # JIKA TIDAK PREMIUM -> BLOKIR
    if not is_premium:
        return await callback_query.answer(
            "Akun anda sudah tidak premium. Silahkan hubungi admin.",
            True,
        )
    # --- AKHIR PERBAIKAN ---

    for X in ubot._ubot:
        if user_id == X.me.id:
            for _ubot_ in await get_userbots():
                if X.me.id == int(_ubot_["name"]):
                    try:
                        ubot._ubot.remove(X)
                        ubot._get_my_id.remove(X.me.id)
                        UB = Ubot(**_ubot_)
                        await UB.start()
                        for mod in loadModule():
                            importlib.reload(
                                importlib.import_module(f"PyroUbot.modules.{mod}")
                            )
                        return await callback_query.edit_message_text(
                            f"✮ ʀᴇꜱᴛᴀʀᴛ ʙᴇʀʜᴀꜱɪʟ ᴅɪʟᴀᴋᴜᴋᴀɴ !\n\n ✮ ɴᴀᴍᴇ: {UB.me.first_name} {UB.me.last_name or ''} | {UB.me.id}"
                        )
                    except Exception as error:
                        return await callback_query.edit_message_text(f"{error}")

@PY.BOT("restart")
async def _(client, message):
    msg = await message.reply("<b>✮ ᴛᴜɴɢɢᴜ sᴇʙᴇɴᴛᴀʀ</b>")
    user_id = message.from_user.id
    
    if user_id not in ubot._get_my_id:
        return await msg.edit(
            f"you don't have acces",
            True,
        )
        
    is_premium = await is_user_subscription_active(client, user_id)
    
    # JIKA TIDAK PREMIUM -> BLOKIR
    if not is_premium:
         return await msg.edit(
            "Akun anda sudah tidak premium. Silahkan hubungi admin.",
        )
    # --- AKHIR PERBAIKAN ---
        
    for X in ubot._ubot:
        if user_id == X.me.id:
            for _ubot_ in await get_userbots():
                if X.me.id == int(_ubot_["name"]):
                    try:
                        ubot._ubot.remove(X)
                        ubot._get_my_id.remove(X.me.id)
                        UB = Ubot(**_ubot_)
                        await UB.start()
                        for mod in loadModule():
                            importlib.reload(
                                importlib.import_module(f"PyroUbot.modules.{mod}")
                            )
                        return await msg.edit(
                            f"✮ ʀᴇꜱᴛᴀʀᴛ ʙᴇʀʜᴀꜱɪʟ ᴅɪʟᴀᴋᴜᴋᴀɴ !\n\n ✮ ɴᴀᴍᴇ: {UB.me.first_name} {UB.me.last_name or ''} | `{UB.me.id}`"
                        )
                    except Exception as error:
                        return await msg.edit(f"{error}")

@PY.CALLBACK("cek_ubot")
@PY.BOT("getubot")
@PY.ADMIN
async def _(client, callback_query):
    await bot.send_message(
        callback_query.from_user.id,
        await MSG.UBOT(0),
        reply_markup=InlineKeyboardMarkup(BTN.UBOT(ubot._ubot[0].me.id, 0)),
    )

@PY.CALLBACK("cek_masa_aktif")
async def _(client, callback_query):
    user_id = int(callback_query.data.split()[1])

    if await is_unlimited_expired(user_id):
        return await callback_query.answer("✮ ᴍᴀsᴀ ᴀᴋᴛɪғ sᴇʟᴀᴍᴀɴʏᴀ", True)

    expired = await get_expired_date(user_id)
    if not expired:
        return await callback_query.answer("✮ sᴜᴅᴀʜ ᴛɪᴅᴀᴋ ᴀᴋᴛɪғ", True)

    now = datetime.now(expired.tzinfo) if expired.tzinfo else datetime.now()
    remaining_days = (expired - now).days
    if remaining_days < 0:
        return await callback_query.answer("✮ sᴜᴅᴀʜ ᴛɪᴅᴀᴋ ᴀᴋᴛɪғ", True)

    return await callback_query.answer(f"✮ ᴛɪɴɢɢᴀʟ {remaining_days} ʜᴀʀɪ ʟᴀɢɪ", True)

@PY.CALLBACK("del_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    if user_id not in await get_list_from_vars(client.me.id, "ADMIN_USERS"):
        return await callback_query.answer(
            f"❌ ᴛᴏᴍʙᴏʟ ɪɴɪ ʙᴜᴋᴀɴ ᴜɴᴛᴜᴋ ᴍᴜ {callback_query.from_user.first_name} {callback_query.from_user.last_name or ''}",
            True,
        )
    try:
        show = await bot.get_users(callback_query.data.split()[1])
        get_id = show.id
        get_mention = f"{get_id}"
    except Exception:
        get_id = int(callback_query.data.split()[1])
        get_mention = f"{get_id}"
    for X in ubot._ubot:
        if get_id == X.me.id:
            await X.unblock_user(bot.me.username)
            await remove_ubot(X.me.id)
            ubot._get_my_id.remove(X.me.id)
            ubot._ubot.remove(X)
            await X.log_out()
            await callback_query.answer(
                f"✮ {get_mention} ʙᴇʀʜᴀsɪʟ ᴅɪʜᴀᴘᴜs ᴅᴀʀɪ ᴅᴀᴛᴀʙᴀsᴇ", True
            )
            await callback_query.edit_message_text(
                await MSG.UBOT(0),
                reply_markup=InlineKeyboardMarkup(
                    BTN.UBOT(ubot._ubot[0].me.id, 0)
                ),
            )
            await bot.send_message(
                X.me.id,
                MSG.EXP_MSG_UBOT(X),
                reply_markup=InlineKeyboardMarkup(BTN.EXP_UBOT()),
            )

    
@PY.CALLBACK("^(p_ub|n_ub)")
async def _(client, callback_query):
    query = callback_query.data.split()
    count = int(query[1])
    if query[0] == "n_ub":
        if count == len(ubot._ubot) - 1:
            count = 0
        else:
            count += 1
    elif query[0] == "p_ub":
        if count == 0:
            count = len(ubot._ubot) - 1
        else:
            count -= 1
    await callback_query.edit_message_text(
        await MSG.UBOT(count),
        reply_markup=InlineKeyboardMarkup(
            BTN.UBOT(ubot._ubot[count].me.id, count)
        ),
    )


@PY.CALLBACK("trial_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    user_name = callback_query.from_user.first_name

    # Check if user already has trial
    trial_data = await get_list_from_vars(client.me.id, "TRIAL_USERS") or []
    if user_id in trial_data:
        return await callback_query.answer("❌ Anda sudah menggunakan trial sebelumnya!", True)
        
    # Check if user already premium
    premium_users, ultra_premium_users = await get_list_from_vars(client.me.id, "PREM_USERS"), await get_list_from_vars(client.me.id, "ULTRA_PREM")
    if user_id in premium_users or user_id in ultra_premium_users:
        return await callback_query.answer("❌ Anda sudah menjadi pengguna premium!", True)

    # Check if max trial users reached
    max_trial = 50  # Maximum trial users
    if len(trial_data) >= max_trial:
        return await callback_query.answer("❌ Trial penuh, coba lagi nanti!", True)

    # --- PERBAIKAN: Tambahkan user ke TRIAL_USERS ---
    await add_to_vars(client.me.id, "TRIAL_USERS", user_id)
    await set_expired_date(user_id, datetime.now() + timedelta(days=1))

    try:
        buttons = [
            # --- PERBAIKAN: Arahkan tombol ke 'add_ubot' ---
            [InlineKeyboardButton("📱 Masukkan Nomor", callback_data="add_ubot")],
            [InlineKeyboardButton("❌ Batal", callback_data="home")]
        ]

        await callback_query.edit_message_text(
            f"""
<b>🎁 TRIAL USERBOT GRATIS</b>

<b>👤 User:</b> {user_name}
<b>⏰ Durasi:</b> 1 Hari
<b>⚡ Limit:</b> 100 perintah/hari

<b>📋 Cara menggunakan:</b>
1. Klik tombol "Masukkan Nomor"
2. Masukkan nomor telepon Anda
3. Masukkan kode verifikasi dari Telegram
4. Userbot trial siap digunakan!

<b>⚠️ Catatan:</b>
• Trial hanya bisa digunakan 1x per user
• Userbot akan otomatis terhapus setelah 1 hari
• Beberapa fitur mungkin dibatasi

<b>🚀 Siap memulai trial?</b>
""",
            reply_markup=InlineKeyboardMarkup(buttons),
            disable_web_page_preview=True
        )

    except Exception as e:
        # Jika ada error, hapus user dari list trial agar bisa coba lagi
        await remove_from_vars(client.me.id, "TRIAL_USERS", user_id)
        await callback_query.answer(f"❌ Error: {str(e)}", True)


# --- FUNGSI start_trial DIHAPUS ---


@PY.BOT("test")
@PY.PRIVATE
async def _(client, message):
    await message.reply("Bot is working! /start should work too.")
