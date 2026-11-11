from datetime import datetime, timedelta

from dateutil.relativedelta import relativedelta
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pytz import timezone as pytz_timezone
from PyroUbot.config import OWNER_ID, is_owner
from PyroUbot import *


__MODULE__ = "owner_bot"
__HELP__ = """
<blockquote><b>『 ʙᴀɴᴛᴜᴀɴ ᴏᴡɴᴇʀ ʙᴏᴛ 』</b>

• <b>Premium:</b> <code>{0}prem</code>, <code>{0}unprem</code>, <code>{0}getprem</code>, <code>{0}time</code>, <code>{0}cek</code>
  └ kelola user premium, masa aktif, dan cek status.
• <b>Seller/Admin:</b> <code>{0}seles</code>, <code>{0}unseles</code>, <code>{0}getseles</code>, <code>{0}addadmin</code>, <code>{0}unadmin</code>, <code>{0}getadmin</code>
  └ kelola seller dan admin bot.
• <b>Ultra:</b> <code>{0}addultra</code>, <code>{0}rmultra</code>, <code>{0}getultra</code>, <code>{0}ultra</code>, <code>{0}downgradeultra</code>
  └ kelola user Ultra Premium.
• <b>Owner tools:</b> <code>{0}ownerplus</code>, <code>{0}cheatultra</code>
  └ tool khusus owner untuk akses lanjutan.
</blockquote>
"""
# [PERBAIKAN]: Impor fungsi remove_ubot
from PyroUbot.core.database.userbot import remove_ubot


async def _is_owner(user_id):
    return is_owner(user_id)


async def _is_admin(user_id):
    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")
    return await _is_owner(user_id) or user_id in admin_users


async def _can_manage_premium(user_id):
    seller_users = await get_list_from_vars(bot.me.id, "SELER_USERS")
    return await _is_admin(user_id) or user_id in seller_users


@PY.UBOT("prem")
async def _(client, message):
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return
    user_id, get_bulan = await extract_user_and_reason(message)
    msg = await message.reply("memproses...")
    if not user_id:
        return await msg.edit(f"<b>{message.text} ᴜsᴇʀ_ɪᴅ/ᴜsᴇʀɴᴀᴍᴇ - ʙᴜʟᴀɴ</b>")

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)
    if not get_bulan:
        get_bulan = 1
    try:
        get_bulan = int(get_bulan)
        if get_bulan < 1:
            raise ValueError
    except (TypeError, ValueError):
        return await msg.edit("Durasi bulan harus berupa angka lebih dari 0.")

    prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []

    if user.id in prem_users:
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ꜱᴜᴅᴀʜ ᴘʀᴇᴍɪᴜᴍ</ci></b>
<b>ᴇxᴘɪʀᴇᴅ: {get_bulan} ʙᴜʟᴀɴ</b></blockquote>
"""
        )

    try:
        now = datetime.now(pytz_timezone("Asia/Jakarta"))
        expired = now + relativedelta(months=get_bulan)
        await set_expired_date(user.id, expired)
        await add_to_vars(bot.me.id, "PREM_USERS", user.id)
        await remove_from_vars(bot.me.id, "ULTRA_PREM", user.id)
        await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴇxᴘɪʀᴇᴅ: {get_bulan} ʙᴜʟᴀɴ</b>
<b>ꜱɪʟᴀʜᴋᴀɴ ʙᴜᴋᴀ @{bot.me.username} ᴜɴᴛᴜᴋ ᴍᴇᴍʙᴜᴀᴛ ᴜꜱᴇʀʙᴏᴛ</b></blockquote>
"""
        )
        return await bot.send_message(
            OWNER_ID,
            f"• ɪᴅ-ꜱᴇʟʟᴇʀ: `{message.from_user.id}`\n\n• ɪᴅ-ᴄᴜꜱᴛᴏᴍᴇʀ: `{user_id}`",
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "⁉️ ꜱᴇʟʟᴇʀ",
                            callback_data=f"profil {message.from_user.id}",
                        ),
                        InlineKeyboardButton(
                            "ᴄᴜꜱᴛᴏᴍᴇʀ ⁉️", callback_data=f"profil {user_id}"
                        ),
                    ],
                ]
            ),
        )
    except Exception as error:
        return await msg.edit(error)


# --- [FUNGSI UNPREM YANG DIPERBAIKI] ---
@PY.UBOT("unprem")
async def _(client, message):
    msg = await message.reply("ꜱᴇᴅᴀɴɢ ᴍᴇᴍᴘʀᴏꜱᴇꜱ...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"<b>{message.text} ᴜsᴇʀ_ɪᴅ/ᴜsᴇʀɴᴀᴍᴇ</b>"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")
    is_bot_running = user.id in ubot._get_my_id

    if user.id not in prem_users and not is_bot_running:
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ᴛɪᴅᴀᴋ ᴛᴇʀᴅᴀꜰᴛᴀʀ</ci></b></blockquote>
"""
        )
        
    try:
        # 1. Hapus dari PREM_USERS
        if user.id in prem_users:
            await remove_from_vars(bot.me.id, "PREM_USERS", user.id)
        
        # 2. Hapus expired date
        await rem_expired_date(user_id)
        
        # 3. [PERBAIKAN] Hapus sesi bot dari database dan list
        keterangan_bot = ""
        if user.id in ubot._get_my_id:
            for X in ubot._ubot:
                if user.id == X.me.id:
                    # Hapus dari database userbot
                    await remove_ubot(X.me.id) 
                    # Hapus dari list sesi aktif
                    ubot._get_my_id.remove(X.me.id)
                    ubot._ubot.remove(X)
                    # Logout (opsional, tapi disarankan)
                    await X.log_out() 
                    keterangan_bot = "\nSesi userbot telah dihapus."
                    
                    try:
                        await bot.send_message(user.id, "Masa premium Anda telah dicabut. Sesi Userbot Anda telah dihapus.")
                    except Exception:
                        pass
                    break
        
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ᴛᴇʟᴀʜ ᴅɪ ʜᴀᴘᴜꜱ ᴅᴀʀɪ ᴅᴀᴛᴀʙᴀꜱᴇ.{keterangan_bot}</ci></b></blockquote>
"""
        )
    except Exception as error:
        return await msg.edit(error)
# --- [AKHIR FUNGSI UNPREM] ---
        

@PY.UBOT("getprem")
async def _(client, message):
    text = ""
    count = 0
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return
    prem = await get_list_from_vars(bot.me.id, "PREM_USERS")
    prem_users = []

    for user_id in prem:
        try:
            user = await bot.get_users(user_id)
            count += 1
            userlist = f"• {count}: <a href=tg://user?id={user.id}>{user.first_name} {user.last_name or ''}</a> > <code>{user.id}</code>"
        except Exception:
            continue
        text += f"<blockquote><b>{userlist}\n</blockquote></b>"
    if not text:
        await message.reply_text("ᴛɪᴅᴀᴋ ᴀᴅᴀ ᴘᴇɴɢɢᴜɴᴀ ʏᴀɴɢ ᴅɪᴛᴇᴍᴜᴋᴀɴ")
    else:
        await message.reply_text(text)


@PY.UBOT("seles")
async def _(client, message):
    user = message.from_user
    if not is_owner(user.id):
        return
    msg = await message.reply("ꜱᴇᴅᴀɴɢ ᴍᴇᴍᴘʀᴏꜱᴇꜱ...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"<b>{message.text} ᴜsᴇʀ_ɪᴅ/ᴜsᴇʀɴᴀᴍᴇ</b>"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    sudo_users = await get_list_from_vars(bot.me.id, "SELER_USERS")

    if user.id in sudo_users:
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ꜱᴜᴅᴀʜ ʀᴇꜱᴇʟʟᴇʀ</ci></b></blockquote>
"""
        )

    try:
        await add_to_vars(bot.me.id, "SELER_USERS", user.id)
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ʀᴇꜱᴇʟʟᴇʀ</ci></b>
<b>ꜱɪʟᴀʜᴋᴀɴ ʙᴜᴋᴀ @{bot.me.username}</b></blockquote>
"""
        )
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("unseles")
async def _(client, message):
    user = message.from_user
    if not is_owner(user.id):
        return
    msg = await message.reply("ꜱᴇᴅᴀɴɢ ᴍᴇᴍᴘʀᴏꜱᴇꜱ...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"<b>{message.text} ᴜsᴇʀ_ɪᴅ/ᴜsᴇʀɴᴀᴍᴇ</b>"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    seles_users = await get_list_from_vars(bot.me.id, "SELER_USERS")

    if user.id not in seles_users:
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ᴛɪᴅᴀᴋ ᴛᴇʀᴅᴀꜰᴛᴀʀ</ci></b></blockquote>
"""
        )

    try:
        await remove_from_vars(bot.me.id, "SELER_USERS", user.id)
        return await msg.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})</b>
<b>ɪᴅ: `{user.id}`</b>
<b>ᴋᴇᴛᴇʀᴀɴɢᴀɴ: ᴛᴇʟᴀʜ ᴅɪ ʜᴀᴘᴜꜱ ᴅᴀʀɪ ᴅᴀᴛᴀʙᴀꜱᴇ</ci></b></blockquote>
"""
        )
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("getseles")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    Sh = await message.reply("ꜱᴇᴅᴀɴɢ ᴍᴇᴍᴘʀᴏꜱᴇꜱ...")
    seles_users = await get_list_from_vars(bot.me.id, "SELER_USERS")

    if not seles_users:
        return await Sh.edit("ᴅᴀꜰᴛᴀʀ ꜱᴇʟʟᴇʀ ᴋᴏꜱᴏɴɢ")

    seles_list = []
    for user_id in seles_users:
        try:
            user = await client.get_users(int(user_id))
            seles_list.append(
                f"<blockquote>👤 [{user.first_name} {user.last_name or ''}](tg://user?id={user.id}) | `{user.id}`</blockquote>"
            )
        except:
            continue

    if seles_list:
        response = (
            "📋 ᴅᴀꜰᴛᴀʀ ʀᴇꜱᴇʟʟᴇʀ:\n\n"
            + "\n".join(seles_list)
            + f"\n\n• ᴛᴏᴛᴀʟ ʀᴇꜱᴇʟʟᴇʀ: {len(seles_list)}"
        )
        return await Sh.edit(response)
    else:
        return await Sh.edit("ᴛɪᴅᴀᴋ ᴅᴀᴘᴀᴛ ᴍᴇɴɢᴀᴍʙɪʟ ᴅᴀꜰᴛᴀʀ ꜱᴇʟʟᴇʀ")


@PY.UBOT("time")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    Tm = await message.reply("processing . . .")
    bajingan = message.command
    if len(bajingan) != 3:
        return await Tm.edit(f"gunakan /set_time user_id hari")
    user_id = int(bajingan[1])
    get_day = int(bajingan[2])
    print(user_id , get_day)
    try:
        get_id = (await client.get_users(user_id)).id
        user = await client.get_users(user_id)
    except Exception as error:
        return await Tm.edit(error)
    if not get_day:
        get_day = 30
    now = datetime.now(pytz_timezone("Asia/Jakarta"))
    expire_date = now + timedelta(days=int(get_day))
    await set_expired_date(user_id, expire_date)
    await Tm.edit(f"""
💬 INFORMATION
 name: {user.mention}
 id: {get_id}
 aktifkan_selama: {get_day} hari
"""
    )


@PY.UBOT("cek")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    Sh = await message.reply("ᴘʀᴏᴄᴇꜱꜱɪɴɢ . . .")
    user_id = await extract_user(message)
    if not user_id:
        return await Sh.edit("ᴘᴇɴɢɢᴜɴᴀ ᴛɪᴅᴀᴋ ᴛᴇᴍᴜᴋᴀɴ")
    try:
        get_exp = await get_expired_date(user_id)
        sh = await client.get_users(user_id)
    except Exception as error:
        return await Sh.ediit(error)
    if get_exp is None:
        await Sh.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: {sh.mention}</b>
<b>ɪᴅ: `{user_id}`</b>
<b>ᴘʟᴀɴ : ɴᴏɴᴇ</b>
<b>ᴘʀᴇꜰɪx : .</b>
<b>ᴇxᴘɪʀᴇᴅ : ɴᴏɴᴀᴋᴛɪꜰ</b></blockquote>
""")
    else:
        SH = await ubot.get_prefix(user_id)
        exp = get_exp.strftime("%d-%m-%Y")
        if user_id in await get_list_from_vars(bot.me.id, "ULTRA_PREM"):
            status = "SuperUltra"
        else:
            status = "Premium"
        await Sh.edit(f"""
<blockquote><b>ɴᴀᴍᴇ: {sh.mention}</b>
<b>ɪᴅ: `{user_id}`</b>
<b>ᴘʟᴀɴ : {status}</b>
<b>ᴘʀᴇꜰɪx : {' '.join(SH)}</b>
<b>ᴇxᴘɪʀᴇᴅ : {exp}</b></blockquote>
"""
        )


@PY.UBOT("addadmin")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    msg = await message.reply("sedang memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"{message.text} user_id/username"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")

    if user.id in admin_users:
        return await msg.edit(f"""
💬 INFORMATION
name: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})
id: {user.id}
keterangan: sudah dalam daftar
"""
        )

    try:
        await add_to_vars(bot.me.id, "ADMIN_USERS", user.id)
        return await msg.edit(f"""
💬 INFORMATION
name: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})
id: {user.id}
keterangan: admin
"""
        )
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("unadmin")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    msg = await message.reply("sedang memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"{message.text} user_id/username"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")

    if user.id not in admin_users:
        return await msg.edit(f"""
💬 INFORMATION
name: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})
id: {user.id}
keterangan: tidak daam daftar
"""
        )

    try:
        await remove_from_vars(bot.me.id, "ADMIN_USERS", user.id)
        return await msg.edit(f"""
💬 INFORMATION
name: [{user.first_name} {user.last_name or ''}](tg://user?id={user.id})
id: {user.id}
keterangan: unadmin
"""
        )
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("getadmin")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return
    Sh = await message.reply("sedang memproses...")
    admin_users = await get_list_from_vars(bot.me.id, "ADMIN_USERS")

    if not admin_users:
        return await Sh.edit("<s>daftar admin kosong</s>")

    admin_list = []
    for user_id in admin_users:
        try:
            user = await client.get_users(int(user_id))
            admin_list.append(
                f"👤 [{user.first_name} {user.last_name or ''}](tg://user?id={user.id}) | {user.id}"
            )
        except:
            continue

    if admin_list:
        response = (
            "📋 daftar admin:\n\n"
            + "\n".join(admin_list)
            + f"\n\n⚜️ total admin: {len(admin_list)}"
        )
        return await Sh.edit(response)
    else:
        return await Sh.edit("tidak dapat mengambil daftar admin")

@PY.UBOT("addultra")
async def _(client, message):
    prs = await EMO.PROSES(client)
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return await message.reply_text(f"{ggl}mau ngapain kamu ?")
    msg = await message.reply(f"{prs}sedang memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"{ggl}{message.text} user_id/username"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")

    if user.id in ultra_users:
        return await msg.edit(f"{ggl}sudah menjadi superultra!")

    try:
        await add_to_vars(bot.me.id, "ULTRA_PREM", user.id)
        await remove_from_vars(bot.me.id, "PREM_USERS", user.id)
        return await msg.edit(f"{brhsl}berhasil menjadi superultra")
    except Exception as error:
        return await msg.edit(error)

@PY.UBOT("rmultra")
async def _(client, message):
    prs = await EMO.PROSES(client)
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return await message.reply_text(f"{ggl}mau ngapain kamu ?")
    msg = await message.reply(f"{prs}sedang memproses...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(
            f"{ggl}{message.text} user_id/username"
        )

    try:
        user = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")

    if user.id not in ultra_users:
        return await msg.edit(f"{ggl}tidak ada di dalam database superultra")

    try:
        await remove_from_vars(bot.me.id, "ULTRA_PREM", user.id)
        return await msg.edit(f"{brhsl}berhasil di hapus dari daftar superultra")
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("getultra")
async def _(client, message):
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return

    msg = await message.reply("sedang memproses...")
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")

    if not ultra_users:
        return await msg.edit("daftar ultra premium kosong")

    lines = []
    for idx, user_id in enumerate(ultra_users, start=1):
        try:
            target = await client.get_users(int(user_id))
            lines.append(
                f"{idx}. [{target.first_name} {target.last_name or ''}](tg://user?id={target.id}) | `{target.id}`"
            )
        except Exception:
            continue

    if not lines:
        return await msg.edit("tidak dapat mengambil daftar ultra premium")

    await msg.edit("📋 daftar ultra premium:\n\n" + "\n".join(lines))


@PY.UBOT("ultra")
async def _(client, message):
    user = message.from_user
    if not await _can_manage_premium(user.id):
        return

    msg = await message.reply("sedang memproses...")
    args = message.text.split(maxsplit=3)
    if len(args) < 3 or args[1].lower() not in {"add", "del", "down", "downgrade", "info"}:
        return await msg.edit(
            "format:\n"
            "`ultra add <user_id/username> [bulan]`\n"
            "`ultra del <user_id/username>`\n"
            "`ultra down <user_id/username>`\n"
            "`ultra info <user_id/username>`"
        )

    action = args[1].lower()
    user_id = args[2]

    try:
        target = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(str(error))

    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")

    if action == "info":
        in_ultra = "ya" if target.id in ultra_users else "tidak"
        prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")
        in_prem = "ya" if target.id in prem_users else "tidak"
        return await msg.edit(
            f"👤 user: [{target.first_name}](tg://user?id={target.id})\n"
            f"🆔 id: `{target.id}`\n"
            f"⭐ premium: {in_prem}\n"
            f"🚀 ultra premium: {in_ultra}"
        )

    if action == "add":
        if target.id in ultra_users:
            return await msg.edit("user sudah ultra premium")

        bulan = 1
        if len(args) >= 4 and args[3].isdigit():
            bulan = int(args[3])

        now = datetime.now(pytz_timezone("Asia/Jakarta"))
        expired = now + relativedelta(months=bulan)
        await set_expired_date(target.id, expired)
        await add_to_vars(bot.me.id, "ULTRA_PREM", target.id)
        await remove_from_vars(bot.me.id, "PREM_USERS", target.id)
        try:
            await bot.send_message(
                target.id,
                "🎉 Tier kamu naik ke <b>Ultra Premium</b>!\n\n"
                "Fitur khusus sudah aktif:\n"
                "• <code>ultrafitur</code>\n"
                "• <code>ultraping</code>\n\n"
                f"Durasi aktif: <b>{bulan} bulan</b>.",
            )
        except Exception:
            pass
        return await msg.edit(
            f"berhasil menambahkan ultra premium untuk [{target.first_name}](tg://user?id={target.id}) selama {bulan} bulan"
        )

    if target.id not in ultra_users:
        return await msg.edit("user tidak ada di daftar ultra premium")

    if action in {"down", "downgrade"}:
        prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")
        await remove_from_vars(bot.me.id, "ULTRA_PREM", target.id)
        if target.id not in prem_users:
            await add_to_vars(bot.me.id, "PREM_USERS", target.id)
        try:
            await bot.send_message(
                target.id,
                "ℹ️ Tier kamu diturunkan dari <b>Ultra Premium</b> menjadi <b>Premium biasa</b>.",
            )
        except Exception:
            pass
        return await msg.edit(
            f"berhasil menurunkan [{target.first_name}](tg://user?id={target.id}) menjadi premium biasa"
        )

    await remove_from_vars(bot.me.id, "ULTRA_PREM", target.id)
    return await msg.edit(f"berhasil menghapus ultra premium [{target.first_name}](tg://user?id={target.id})")


@PY.UBOT("downgradeultra")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return

    msg = await message.reply("sedang memproses downgrade superultra...")
    user_id = await extract_user(message)
    if not user_id:
        return await msg.edit(f"{message.text} user_id/username")

    try:
        target = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(error)

    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")
    prem_users = await get_list_from_vars(bot.me.id, "PREM_USERS")

    if target.id not in ultra_users:
        return await msg.edit(f"{target.mention} tidak ada di daftar SuperUltra")

    try:
        await remove_from_vars(bot.me.id, "ULTRA_PREM", target.id)
        if target.id not in prem_users:
            await add_to_vars(bot.me.id, "PREM_USERS", target.id)
        return await msg.edit(
            f"✅ {target.mention} berhasil diturunkan dari SuperUltra menjadi Premium biasa"
        )
    except Exception as error:
        return await msg.edit(error)


@PY.UBOT("ownerplus")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return

    text = (
        "🛠 owner command serba fungsi\n\n"
        "`ownerplus` - tampilkan panel ini\n"
        "`ultra add <id/username> [bulan]` - tambah ultra premium\n"
        "`ultra del <id/username>` - hapus ultra premium\n"
        "`ultra down <id/username>` - turunkan ultra menjadi premium biasa\n"
        "`downgradeultra <id/username>` - turunkan ultra menjadi premium biasa\n"
        "`ultra info <id/username>` - cek status premium dan ultra\n"
        "`cheatultra <id/username> [bulan]` - paksa user jadi ultra premium (tanpa pembayaran)\n"
        "`gicast [teks/reply]` - kirim pesan ke semua grup yang client join\n"
        "`kepogrup` - lihat daftar grup yang client join\n"
        "`getultra` - lihat daftar ultra premium\n"
        "`prem <id/username> [bulan]` - tambah premium biasa\n"
        "`unprem <id/username>` - cabut premium\n"
        "`seles/unseles/getseles` - manajemen reseller\n"
        "`addadmin/unadmin/getadmin` - manajemen admin"
    )
    await message.reply_text(text)


@PY.BOT("cheatultra")
@PY.UBOT("cheatultra")
async def _(client, message):
    user = message.from_user
    if user.id != OWNER_ID:
        return

    msg = await message.reply("sedang memproses cheat ultra...")
    args = message.text.split()
    if len(args) < 2:
        return await msg.edit("format: `cheatultra <user_id/username> [bulan]`")

    target_input = args[1]
    bulan = 1
    if len(args) >= 3:
        try:
            bulan = int(args[2])
            if bulan < 1:
                raise ValueError
        except (TypeError, ValueError):
            return await msg.edit("Durasi bulan harus berupa angka lebih dari 0.")

    try:
        target = await client.get_users(int(target_input) if target_input.lstrip("-").isdigit() else target_input)
    except Exception as error:
        return await msg.edit(str(error))

    now = datetime.now(pytz_timezone("Asia/Jakarta"))
    expired = now + relativedelta(months=bulan)
    await set_expired_date(target.id, expired)
    await add_to_vars(bot.me.id, "ULTRA_PREM", target.id)
    await remove_from_vars(bot.me.id, "PREM_USERS", target.id)

    try:
        await bot.send_message(
            target.id,
            "⚡️ <b>AKSES KHUSUS DIAKTIFKAN</b>\n\n"
            "Akun kamu sekarang menjadi <b>Ultra Premium</b> tanpa pembayaran.\n"
            f"Durasi aktif: <b>{bulan} bulan</b>.",
        )
    except Exception:
        pass

    await msg.edit(
        f"✅ cheat berhasil: [{target.first_name}](tg://user?id={target.id}) sekarang ultra premium selama {bulan} bulan."
    )

async def _format_expired_status(user_id):
    if await is_unlimited_expired(user_id):
        return "Unlimited"
    exp = await get_expired_date(user_id)
    return exp.strftime("%d-%m-%Y") if exp else "Nonaktif"


async def _manage_unlimited_expired(client, message, enable=True):
    actor = message.from_user
    if not actor or not await _can_manage_premium(actor.id):
        return

    msg = await message.reply("sedang memproses...")
    user_id = await extract_user(message)
    if not user_id:
        command = "setunlimited" if enable else "remunlimited"
        return await msg.edit(f"format: <code>{command} user_id/username</code>")

    try:
        target = await client.get_users(user_id)
    except Exception as error:
        return await msg.edit(str(error))

    if enable:
        await set_unlimited_expired(target.id)
        await add_to_vars(bot.me.id, "PREM_USERS", target.id)
        status = "masa aktif unlimited berhasil diberikan"
    else:
        await rem_unlimited_expired(target.id)
        status = "status masa aktif unlimited berhasil dicabut"

    return await msg.edit(
        f"✅ {status}\n"
        f"👤 user: <a href=tg://user?id={target.id}>{target.first_name} {target.last_name or ''}</a>\n"
        f"🆔 id: <code>{target.id}</code>\n"
        f"⏳ expired: <b>{await _format_expired_status(target.id)}</b>"
    )


@PY.BOT("setunlimited")
@PY.UBOT("setunlimited")
async def _(client, message):
    return await _manage_unlimited_expired(client, message, True)


@PY.BOT("remunlimited")
@PY.UBOT("remunlimited")
async def _(client, message):
    return await _manage_unlimited_expired(client, message, False)


@PY.BOT("getunlimited")
@PY.UBOT("getunlimited")
async def _(client, message):
    actor = message.from_user
    if not actor or not await _can_manage_premium(actor.id):
        return

    msg = await message.reply("sedang memproses...")
    premium_users = await get_list_from_vars(bot.me.id, "PREM_USERS") or []
    ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM") or []
    ids = []
    for user_id in premium_users + ultra_users:
        if user_id not in ids and await is_unlimited_expired(int(user_id)):
            ids.append(user_id)

    if not ids:
        return await msg.edit("daftar user unlimited kosong")

    lines = []
    for index, user_id in enumerate(ids, start=1):
        try:
            target = await client.get_users(int(user_id))
            lines.append(f"{index}. <a href=tg://user?id={target.id}>{target.first_name} {target.last_name or ''}</a> | <code>{target.id}</code>")
        except Exception:
            lines.append(f"{index}. <code>{user_id}</code>")

    return await msg.edit("📋 daftar user unlimited:\n\n" + "\n".join(lines))


@PY.BOT("perintah", filters.private)
async def _(client, message):
    actor = message.from_user
    if not actor or not await _can_manage_premium(actor.id):
        return

    text = """
<blockquote><b>📚 DAFTAR PERINTAH ADMIN / OWNER / RESELLER</b></blockquote>

<b>👑 Owner</b>
• <code>/addadmin user_id</code> - tambah admin
• <code>/unadmin user_id</code> - cabut admin
• <code>/getadmin</code> - daftar admin
• <code>/seles user_id</code> - tambah reseller
• <code>/unseles user_id</code> - cabut reseller
• <code>/getseles</code> - daftar reseller
• <code>/restart</code>, <code>/control</code>, <code>/getubot</code> - kontrol bot

<b>🛡 Admin / Reseller</b>
• <code>/prem user_id [bulan]</code> - tambah premium
• <code>/unprem user_id</code> - cabut premium
• <code>/getprem</code> - daftar premium
• <code>/time user_id hari</code> - ubah masa aktif
• <code>/cek user_id</code> - cek status user
• <code>/setunlimited user_id</code> - berikan masa aktif unlimited
• <code>/remunlimited user_id</code> - cabut masa aktif unlimited
• <code>/getunlimited</code> - daftar user unlimited

<b>🚀 Ultra Premium</b>
• <code>/addultra user_id</code> - tambah ultra premium
• <code>/rmultra user_id</code> - cabut ultra premium
• <code>/getultra</code> - daftar ultra premium
• <code>/ultra add user_id [bulan]</code> - tambah ultra dengan durasi
• <code>/ultra del user_id</code> - hapus ultra
• <code>/ultra down user_id</code> - turunkan ke premium
• <code>/ultra info user_id</code> - cek status ultra
• <code>/downgradeultra user_id</code> - downgrade ultra

<b>ℹ️ Catatan</b>
Perintah ini hanya merespons di private chat bot dan hanya untuk owner, admin, atau reseller terdaftar.
</blockquote>
"""
    return await message.reply_text(text)
