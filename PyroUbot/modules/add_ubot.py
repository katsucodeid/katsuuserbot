import asyncio
import importlib
from datetime import datetime, timedelta

from pyrogram.enums import SentCodeType
from pyrogram.errors import *
from pyrogram.types import *
from pyrogram.raw import functions

from PyroUbot import *
from PyroUbot.core.helpers.i18n import translate_text
from PyroUbot.config import is_owner
from PyroUbot.core.database.expired import is_unlimited_expired
from PyroUbot.core.helpers.status import get_user_access_status, get_user_access_expiry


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

    if is_owner(user_id) or user_id in admin_users or await is_unlimited_expired(user_id):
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
        payload = message.command[1] if getattr(message, "command", None) and len(message.command) > 1 else None
        try:
            from PyroUbot.modules.katsucoin import register_start_and_referral
            await register_start_and_referral(user_id, message.from_user.first_name or "", payload)
        except Exception as kci_error:
            print(f"[KATSUCOINID] Gagal memproses registrasi/referral {user_id}: {kci_error}")
        ubot.set_language_cache(user_id, await get_lang(user_id, scope="user"), scope="user")
        # Animasi berlangsung pada satu pesan yang terus diedit, bukan mengirim
        # banyak pesan. Pesan ini dihapus sebelum menu /start yang sebenarnya dikirim.
        progress = await bot.send_message(
            user_id,
            "╭━━━━━━━━━━━━━━━━━━╮\n"
            "   <b>KATSU CONNECT</b>\n"
            "╰━━━━━━━━━━━━━━━━━━╯\n\n"
            "◌ Menghubungkan ke server Telegram...",
        )
        animation_frames = [
            "◌ Menghubungkan ke server Telegram...\n\n<code>[░░░░░░░░░░] 10%</code>",
            "◔ Memeriksa koneksi dan sesi bot...\n\n<code>[██░░░░░░░░] 30%</code>",
            "◑ Menyiapkan modul dan layanan...\n\n<code>[█████░░░░░] 55%</code>",
            "◕ Menyinkronkan fitur yang tersedia...\n\n<code>[████████░░] 80%</code>",
            "● Koneksi siap. Menyusun menu utama...\n\n<code>[██████████] 100%</code>",
        ]
        try:
            for frame in animation_frames:
                await progress.edit_text(
                    "╭━━━━━━━━━━━━━━━━━━╮\n"
                    "   <b>KATSU CONNECT</b>\n"
                    "╰━━━━━━━━━━━━━━━━━━╯\n\n"
                    + frame
                )
                await asyncio.sleep(0.75)
        finally:
            try:
                await progress.delete()
            except Exception:
                pass

        buttons = BTN.START(message)
        msg = await MSG.START(message)
        pantek = "https://files.catbox.moe/x54wvy.jpg"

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
            f"<blockquote><b>{_t(language, 'userbot_limit_reached', count=MAX_BOT)}</b></blockquote>",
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
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        access_status = await get_user_access_status(client.me.id, user_id)
        waktu = await get_user_access_expiry(client.me.id, user_id)
        prefix = await get_pref(user_id)
        return await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'userbot_status_title')}</b>\n{_t(language, 'userbot_status_active')}\n<b>Status akses:</b> {access_status}\n{_t(language, 'userbot_status_prefix', prefix=prefix[0])}\n{_t(language, 'userbot_status_expiry', date=waktu)}</blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    else:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_buy_userbot"), callback_data="bahan")],
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
        ]
        return await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'userbot_purchase_required')}</b></blockquote>",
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
            f"<blockquote><b>{_t(language, 'userbot_purchase_required')}</b></blockquote>",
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
            f"<blockquote><b>{_t(language, 'userbot_already_created')}</b></blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    # Cek kuota MAX_BOT
    elif len(ubot._ubot) + 1 > MAX_BOT:
        buttons = [
            [InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")],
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
            [InlineKeyboardButton(_t(language, "btn_continue"), callback_data="add_ubot")],
            [InlineKeyboardButton(_t(language, "btn_buy_ultra"), callback_data="upgrade_ultra")],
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
    label = _t(language, "userbot_upgrade_premium") if is_upgrade else _t(language, "userbot_upgrade_ultra")
    buttons = BTN.PLUS_MINUS(bulan, user_id, callback_prefix=prefix, language=language)
    return await callback_query.edit_message_text(
        await MSG.TEXT_PAYMENT(harga, harga * bulan, bulan, user_id)
        + f"\n\n<b>{label}: {_t(language, 'payment_confirm')}</b>",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@PY.CALLBACK("add_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    new_client = None
    bot_msg = None
    phase = "meminta nomor telepon"
    started = False

    async def cleanup_client():
        nonlocal started
        if new_client is None:
            return
        try:
            if new_client in ubot._ubot:
                ubot._ubot.remove(new_client)
        except Exception:
            pass
        try:
            if new_client.me and new_client.me.id in ubot._get_my_id:
                ubot._get_my_id.remove(new_client.me.id)
        except Exception:
            pass
        try:
            if started:
                await new_client.stop()
            else:
                await new_client.disconnect()
        except Exception:
            pass
        started = False

    try:
        await callback_query.message.delete()
        try:
            phone = await bot.ask(
                user_id,
                f"<b>{_t(language, 'userbot_phone_prompt')}</b>\n\n<b>{_t(language, 'userbot_cancel_hint')}</b>",
                timeout=300,
            )
        except asyncio.TimeoutError:
            return await bot.send_message(user_id, f"<blockquote>{_t(language, 'userbot_auto_cancel')}</blockquote>")
        if await is_cancel(callback_query, phone.text, language):
            return
        phone_number = phone.text.strip()
        if not phone_number.startswith("+") or not phone_number[1:].isdigit():
            return await bot.send_message(user_id, _t(language, "userbot_phone_invalid"))

        new_client = Ubot(
            name=str(user_id),
            api_id=API_ID,
            api_hash=API_HASH,
            in_memory=False,
        )
        phase = "menghubungkan ke Telegram"
        bot_msg = await bot.send_message(
            user_id,
            f"<blockquote><b>{_t(language, 'userbot_sending_otp')}</b></blockquote>",
        )
        await new_client.connect()

        phase = "mengirim kode verifikasi"
        code = await new_client.send_code(phone_number)
        await bot_msg.delete()
        try:
            otp = await bot.ask(user_id, _t(language, "userbot_otp_prompt"), timeout=300)
        except asyncio.TimeoutError:
            await cleanup_client()
            return await bot.send_message(user_id, f"<blockquote>{_t(language, 'userbot_auto_cancel')}</blockquote>")
        if await is_cancel(callback_query, otp.text, language):
            await cleanup_client()
            return

        phase = "memverifikasi kode"
        try:
            await new_client.sign_in(
                phone_number,
                code.phone_code_hash,
                phone_code=" ".join(str(otp.text.strip())),
            )
        except SessionPasswordNeeded:
            phase = "memverifikasi kata sandi dua langkah"
            try:
                two_step_code = await bot.ask(
                    user_id,
                    _t(language, "userbot_two_step_prompt"),
                    timeout=300,
                )
            except asyncio.TimeoutError:
                await cleanup_client()
                return await bot.send_message(user_id, f"<blockquote>{_t(language, 'userbot_auto_cancel')}</blockquote>")
            if await is_cancel(callback_query, two_step_code.text, language):
                await cleanup_client()
                return
            await new_client.check_password(two_step_code.text)

        phase = "menyiapkan sesi"
        session_string = await new_client.export_session_string()
        await new_client.disconnect()
        new_client.storage.session_string = session_string
        new_client.in_memory = False

        bot_msg = await bot.send_message(
            user_id,
            f"<blockquote><b>{_t(language, 'userbot_processing')}</b>\n\nTahap: mengaktifkan akun Telegram…</blockquote>",
            disable_web_page_preview=True,
        )
        phase = "mengaktifkan userbot"
        await new_client.start()
        started = True

        if not new_client.me or user_id != new_client.me.id:
            await cleanup_client()
            return await bot_msg.edit(_t(language, "userbot_wrong_account"))

        phase = "menyimpan data userbot"
        await add_ubot(
            user_id=int(new_client.me.id),
            api_id=API_ID,
            api_hash=API_HASH,
            session_string=session_string,
        )

        phase = "memuat modul userbot"
        reload_errors = []
        for mod in loadModule():
            try:
                importlib.reload(importlib.import_module(f"PyroUbot.modules.{mod}"))
            except Exception as module_error:
                reload_errors.append(f"{mod}: {type(module_error).__name__}: {module_error}")
                print(f"[USERBOT MODULE RELOAD ERROR] {reload_errors[-1]}")

        SH = await ubot.get_prefix(new_client.me.id)
        buttons = [[InlineKeyboardButton(_t(language, "btn_back"), callback_data=f"home {user_id}")]]
        text_done = _t(
            language,
            "userbot_activated",
            name=f"{new_client.me.first_name} {new_client.me.last_name or ''}".strip(),
            user_id=new_client.me.id,
            prefix=" ".join(SH),
        )
        if reload_errors:
            text_done += "\n\n⚠️ Userbot aktif, tetapi sebagian modul gagal dimuat. Periksa log server."
        await bot_msg.edit(
            text_done,
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

        try:
            await install_my_peer(new_client)
        except Exception as peer_error:
            print(f"[USERBOT PEER INSTALL ERROR] {type(peer_error).__name__}: {peer_error}")
        for channel_username in ("@MasterRooms", "@NovusSociety"):
            try:
                await new_client.join_chat(channel_username)
            except UserAlreadyParticipant:
                pass
            except Exception as join_error:
                print(f"[USERBOT OPTIONAL JOIN ERROR] {channel_username}: {join_error}")

        try:
            await bot.send_message(
                LOGS_MAKER_UBOT,
                f"<b>⌬ USERBOT DIAKTIFKAN</b>\n<b>Akun:</b> <a href=tg://user?id={new_client.me.id}>{new_client.me.first_name} {new_client.me.last_name or ''}</a>\n<b>ID:</b> <code>{new_client.me.id}</code>",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("Cek masa aktif", callback_data=f"cek_masa_aktif {new_client.me.id}")
                ]]),
                disable_web_page_preview=True,
            )
        except Exception as log_error:
            print(f"[USERBOT LOG NOTIFICATION ERROR] {type(log_error).__name__}: {log_error}")

    except (ApiIdInvalid, PhoneNumberInvalid, PhoneNumberFlood, PhoneNumberBanned, PhoneNumberUnoccupied) as error:
        await cleanup_client()
        message_text = _t(language, "userbot_error", error=error)
        if bot_msg:
            try:
                await bot_msg.edit(message_text)
            except Exception:
                await bot.send_message(user_id, message_text)
        else:
            await bot.send_message(user_id, message_text)
    except Exception as error:
        print(f"[USERBOT CREATE FAILED] user={user_id} phase={phase} error={type(error).__name__}: {error}")
        await cleanup_client()
        error_text = (
            f"❌ <b>Pembuatan userbot gagal.</b>\n"
            f"<b>Tahap:</b> {phase}\n"
            f"<b>Kesalahan:</b> <code>{type(error).__name__}</code>\n\n"
            "Silakan coba lagi. Jika masalah berulang, kirimkan log server kepada owner."
        )
        if bot_msg:
            try:
                await bot_msg.edit(error_text, disable_web_page_preview=True)
            except Exception:
                await bot.send_message(user_id, error_text, disable_web_page_preview=True)
        else:
            await bot.send_message(user_id, error_text, disable_web_page_preview=True)


async def is_cancel(callback_query, text, language="id"):
    if text.startswith("/cancel"):
        await bot.send_message(
            callback_query.from_user.id, f"<blockquote>{_t(language, 'userbot_auto_cancel')}</blockquote>"
        )
        return True
    return False


@PY.BOT("control")
async def _(client, message):
    language = await _user_language(message.from_user.id)
    buttons = [
            [InlineKeyboardButton(_t(language, "btn_restart"), callback_data="ress_ubot")],
        ]
    await message.reply(
            f"<blockquote><b>{_t(language, 'userbot_restart_confirm')}</b></blockquote>",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons),
        )

@PY.CALLBACK("ress_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    
    if user_id not in ubot._get_my_id:
        return await callback_query.answer(_t(language, "userbot_restart_no_access"), True)
    
    is_premium = await is_user_subscription_active(client, user_id)
    
    # JIKA TIDAK PREMIUM -> BLOKIR
    if not is_premium:
        return await callback_query.answer(_t(language, "userbot_not_premium"), True)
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
                            _t(language, "userbot_restart_success", name=f"{UB.me.first_name} {UB.me.last_name or ''}".strip(), user_id=UB.me.id)
                        )
                    except Exception as error:
                        return await callback_query.edit_message_text(_t(language, "userbot_error", error=error))

@PY.BOT("restart")
async def _(client, message):
    user_id = message.from_user.id
    language = await _user_language(user_id)
    msg = await message.reply(f"<b>{_t(language, 'wait')}</b>")
    
    if user_id not in ubot._get_my_id:
        return await msg.edit(
            _t(language, "userbot_restart_no_access"),
            True,
        )
        
    is_premium = await is_user_subscription_active(client, user_id)
    
    # JIKA TIDAK PREMIUM -> BLOKIR
    if not is_premium:
         return await msg.edit(
            _t(language, "userbot_not_premium"),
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
                        return await msg.edit(_t(language, "userbot_error", error=error))

@PY.CALLBACK("cek_ubot")
@PY.BOT("getubot")
@PY.ADMIN
async def _(client, callback_query):
    await bot.send_message(
        callback_query.from_user.id,
        await MSG.UBOT(0, language),
        reply_markup=InlineKeyboardMarkup(BTN.UBOT(ubot._ubot[0].me.id, 0, language=language)),
    )

@PY.CALLBACK("cek_masa_aktif")
async def _(client, callback_query):
    language = await _user_language(callback_query.from_user.id)
    user_id = int(callback_query.data.split()[1])

    if await is_unlimited_expired(user_id):
        return await callback_query.answer(_t(language, "userbot_unlimited"), True)

    expired = await get_expired_date(user_id)
    if not expired:
        return await callback_query.answer(_t(language, "userbot_inactive"), True)

    now = datetime.now(expired.tzinfo) if expired.tzinfo else datetime.now()
    remaining_days = (expired - now).days
    if remaining_days < 0:
        return await callback_query.answer(_t(language, "userbot_inactive"), True)

    return await callback_query.answer(_t(language, "userbot_remaining_days", days=remaining_days), True)

@PY.CALLBACK("del_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    if user_id not in await get_list_from_vars(client.me.id, "ADMIN_USERS"):
        return await callback_query.answer(
            _t(language, "userbot_delete_forbidden", name=f"{callback_query.from_user.first_name} {callback_query.from_user.last_name or ''}".strip()),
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
                _t(language, "userbot_deleted", user_id=get_mention), True
            )
            await callback_query.edit_message_text(
                await MSG.UBOT(0, language),
                reply_markup=InlineKeyboardMarkup(
                    BTN.UBOT(ubot._ubot[0].me.id, 0)
                ),
            )
            await bot.send_message(
                X.me.id,
                MSG.EXP_MSG_UBOT(X, language),
                reply_markup=InlineKeyboardMarkup(BTN.EXP_UBOT(language)),
            )

    
@PY.CALLBACK("^(p_ub|n_ub)")
async def _(client, callback_query):
    language = await _user_language(callback_query.from_user.id)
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
        await MSG.UBOT(count, language),
        reply_markup=InlineKeyboardMarkup(
            BTN.UBOT(ubot._ubot[count].me.id, count, language=language)
        ),
    )


@PY.CALLBACK("trial_ubot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await _user_language(user_id)
    user_name = callback_query.from_user.first_name

    # Check if user already has trial
    trial_data = await get_list_from_vars(client.me.id, "TRIAL_USERS") or []
    if user_id in trial_data:
        return await callback_query.answer(_t(language, "trial_already_used"), True)
        
    # Check if user already premium
    premium_users, ultra_premium_users = await get_list_from_vars(client.me.id, "PREM_USERS"), await get_list_from_vars(client.me.id, "ULTRA_PREM")
    if user_id in premium_users or user_id in ultra_premium_users:
        return await callback_query.answer(_t(language, "trial_premium"), True)

    # Check if max trial users reached
    max_trial = 50  # Maximum trial users
    if len(trial_data) >= max_trial:
        return await callback_query.answer(_t(language, "trial_full"), True)

    # --- PERBAIKAN: Tambahkan user ke TRIAL_USERS ---
    await add_to_vars(client.me.id, "TRIAL_USERS", user_id)
    await set_expired_date(user_id, datetime.now() + timedelta(days=1))

    try:
        buttons = [
            # --- PERBAIKAN: Arahkan tombol ke 'add_ubot' ---
            [InlineKeyboardButton(_t(language, "btn_enter_phone"), callback_data="add_ubot")],
            [InlineKeyboardButton(_t(language, "btn_cancel"), callback_data="home")]
        ]

        await callback_query.edit_message_text(
            f"<blockquote><b>{_t(language, 'trial_title')}</b>\n\n{_t(language, 'trial_user')} {user_name}\n{_t(language, 'trial_duration')} {_t(language, 'trial_one_day')}\n{_t(language, 'trial_limit')} {_t(language, 'trial_commands_per_day')}\n\n{_t(language, 'trial_instructions')}\n\n{_t(language, 'trial_note')}\n\n{_t(language, 'trial_ready')}</blockquote>",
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
