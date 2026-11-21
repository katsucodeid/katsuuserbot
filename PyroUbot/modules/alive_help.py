import random
import re
import os
import platform
import subprocess
import sys
import traceback
from datetime import datetime
from io import BytesIO, StringIO
from PyroUbot.config import OWNER_ID, is_owner
import psutil
from PyroUbot import *
from datetime import datetime
from time import time

from pyrogram.raw.functions import Ping
from pyrogram.types import *

from PyroUbot import *

__MODULE__ = "alive_help"
__HELP__ = """
<blockquote><b>『 ʙᴀɴᴛᴜᴀɴ ᴀʟɪᴠᴇ & ʜᴇʟᴘ 』</b>

• <b>ᴘᴇʀɪɴᴛᴀʜ:</b> <code>{0}alive</code>
  └ menampilkan status userbot, ping, uptime, dan info akun.
• <b>ᴘᴇʀɪɴᴛᴀʜ:</b> <code>{0}help</code> [module]
  └ membuka menu bantuan atau bantuan module tertentu.
• <b>BOT:</b> <code>/anu</code>
  └ membuka panel bantuan melalui bot utama.
</blockquote>
"""

OWNER_ONLY_HELP_MODULES = {
    "owner_bot",
    "owner_suite",
    "owner_gicast",
    "eval",
    "ᴅʙ_ᴄᴏɴᴛʀᴏʟ",
    "ʙʀᴏᴀᴅᴄᴀsᴛ_ʙᴏᴛ",
    "ʙʀᴏᴀᴅᴄᴀꜱᴛ",
    "topcmd",
    "updater",
    "quick_panel_admin",
    "add_ubot",
    "qris_boysz",
    "ᴏɴɢɴᴇʀ",
    "freekingz",
    "ɢʟᴏʙᴀʟ",
}


def visible_help_commands():
    return {
        module_name: module
        for module_name, module in HELP_COMMANDS.items()
        if module_name not in OWNER_ONLY_HELP_MODULES
    }

@PY.UBOT("alive")
@PY.TOP_CMD
async def _(client, message):
    try:
        x = await client.get_inline_bot_results(
            bot.me.username, f"alive {message.id} {client.me.id}"
        )
        await message.reply_inline_bot_result(x.query_id, x.results[0].id, quote=True)
    except Exception as error:
        await message.reply(error)
    



@PY.INLINE("^alive")
async def _(client, inline_query):
    psr = await EMO.PASIR(client)
    get_id = inline_query.query.split()
    for my in ubot._ubot:
        if int(get_id[2]) == my.me.id:
            try:
                peer = my._get_my_peer[my.me.id]
                users = len(peer["pm"])
                group = len(peer["gc"])
            except Exception:
                users = random.randrange(await my.get_dialogs_count())
                group = random.randrange(await my.get_dialogs_count())
            exp = await get_user_access_expiry(client.me.id, my.me.id)
            status = await get_user_access_status(client.me.id, my.me.id)
                
            language = await ubot.get_language(my.me.id, scope="ubot")
            button = BTN.ALIVE(get_id, language)
            start = datetime.now()
            await my.invoke(Ping(ping_id=0))
            ping = (datetime.now() - start).microseconds / 1000
            uptime = await get_time((time() - start_time))
            psr = await EMO.PASIR(client)
            msg = f"""
<blockquote>⌬ {bot.me.mention}
ᚗ {translate_text(language, 'alive_status')}: {status}
ᚗ {psr} {translate_text(language, 'alive_expired_on')}: {exp}
ᚗ {translate_text(language, 'alive_dc_id')}: {my.me.dc_id}
ᚗ {translate_text(language, 'alive_ping_dc')}: {ping} ms
ᚗ {translate_text(language, 'alive_peer_users')}: {users} users
ᚗ {translate_text(language, 'alive_peer_group')}: {group} group
ᚗ {translate_text(language, 'alive_start_uptime')}: {uptime}</blockquote>
        <blockquote><b>ᴋ ᴧ ᴛ ꜱ ᴜ   ᴄ ᴏ ᴅ ᴇ</b></blockquote>
"""
            await client.answer_inline_query(
                inline_query.id,
                cache_time=300,
                results=[
                    (
                        InlineQueryResultArticle(
                            title="♅",
                            reply_markup=InlineKeyboardMarkup(button),
                            input_message_content=InputTextMessageContent(msg),
                        )
                    )
                ],
            )


@PY.CALLBACK("alv_cls")
async def _(client, callback_query):
    get_id = callback_query.data.split()
    if not callback_query.from_user.id == int(get_id[2]):
        return
    unPacked = unpackInlineMessage(callback_query.inline_message_id)
    for my in ubot._ubot:
        if callback_query.from_user.id == int(my.me.id):
            await my.delete_messages(
                unPacked.chat_id, [int(get_id[1]), unPacked.message_id]
            )


@PY.BOT("anu")
@PY.ADMIN
async def _(client, message):
    language = await ubot.get_language(message.from_user.id, scope="user")
    buttons = BTN.BOT_HELP(message, language)
    sh = await message.reply(translate_text(language, "help_menu_information"), reply_markup=InlineKeyboardMarkup(buttons))
    

@PY.CALLBACK("balik")
async def _(client, callback_query):
    language = await ubot.get_language(callback_query.from_user.id, scope="user")
    buttons = BTN.BOT_HELP(callback_query, language)
    sh = await callback_query.message.edit(translate_text(language, "help_menu_information"), reply_markup=InlineKeyboardMarkup(buttons))

@PY.CALLBACK("reboot")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await ubot.get_language(user_id, scope="user")
    if not is_owner(user_id) and user_id not in (await get_list_from_vars(client.me.id, "ADMIN_USERS") or []):
        return await callback_query.answer(translate_text(language, "help_unauthorized_button"), True)
    await callback_query.answer("♻️ Menyiapkan restart...", show_alert=False)
    from PyroUbot.modules.updater import restart_service
    await restart_service(client, callback_query.message, actor=callback_query.from_user)

@PY.CALLBACK("update")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    language = await ubot.get_language(user_id, scope="user")
    if not is_owner(user_id):
        return await callback_query.answer(translate_text(language, "help_unauthorized_button"), True)
    await callback_query.answer("⏳ Memeriksa pembaruan repository...", show_alert=False)
    from PyroUbot.modules.updater import ngentod
    await ngentod(client, callback_query.message, actor=callback_query.from_user)


def build_help_text(user, language, prefixes):
    full_name = f"{user.first_name} {user.last_name or ''}".strip()
    return (
        f"<blockquote><b>✮ {translate_text(language, 'help_menu_title')} "
        f"<a href=tg://user?id={user.id}>{full_name}</a>\n"
        f" • {translate_text(language, 'plugins')}: {len(visible_help_commands())}\n"
        f" • {translate_text(language, 'prefix')}: {' '.join(prefixes)}\n"
        f" • {translate_text(language, 'powered_by')} @KatsuCodeID</b></blockquote>"
    )


async def send_help_menu(message, user_id=None):
    user_id = user_id or message.from_user.id
    prefixes = await ubot.get_prefix(user_id)
    language = await ubot.get_language(user_id, scope="ubot")
    text = build_help_text(message.from_user, language, prefixes)
    return await message.reply(
        text,
        reply_markup=InlineKeyboardMarkup(paginate_modules(0, visible_help_commands(), "help")),
        disable_web_page_preview=True,
    )


@PY.UBOT("help")
async def user_help(client, message):
    if not get_arg(message):
        try:
            x = await client.get_inline_bot_results(bot.me.username, "user_help")
            await message.reply_inline_bot_result(x.query_id, x.results[0].id)
        except Exception:
            await send_help_menu(message, client.me.id)
    else:
        module = (get_arg(message))
        if get_arg(message) in HELP_COMMANDS:
            prefix = await ubot.get_prefix(client.me.id)
            language = await client.get_language(client.me.id)
            help_text = HELP_COMMANDS[get_arg(message)].__HELP__
            if get_arg(message) == "translate":
                help_text = translate_text(language, "translate_help")
            else:
                help_text = await translate_help_text(
                    language,
                    HELP_COMMANDS[get_arg(message)].__name__.split(".")[-1],
                    help_text,
                )
            await message.reply(
                help_text.format(next((p) for p in prefix)),
                quote=True,
            )
        else:
            await message.reply(
                f"<b>⌭ {await tr(client, 'no_module_found')} <code>{module}</code></b>"
            )

@PY.INLINE("^user_help")
async def user_help_inline(client, inline_query):
    SH = await ubot.get_prefix(inline_query.from_user.id)
    language = await ubot.get_language(inline_query.from_user.id)
    msg = build_help_text(inline_query.from_user, language, SH)
    results = [InlineQueryResultArticle(
        title=translate_text(language, "help_menu_title"),
        reply_markup=InlineKeyboardMarkup(paginate_modules(0, visible_help_commands(), "help")),
        input_message_content=InputTextMessageContent(msg),
    )]
    await client.answer_inline_query(inline_query.id, cache_time=60, results=results)

@PY.CALLBACK("^close_user")
async def close_usernya(client, callback_query):
    if not getattr(callback_query, "inline_message_id", None):
        return await callback_query.message.delete()

    unPacked = unpackInlineMessage(callback_query.inline_message_id)
    for x in ubot._ubot:
        if callback_query.from_user.id == int(x.me.id):
            await x.delete_messages(
                unPacked.chat_id, unPacked.message_id
            )

@PY.CALLBACK("help_(.*?)")
async def help_callback(client, callback_query):
    # Akui callback segera agar tombol tidak terlihat macet saat proses edit.
    try:
        await callback_query.answer()
    except Exception:
        pass

    mod_match = re.match(r"help_module\((.+?)\)", callback_query.data)
    prev_match = re.match(r"help_prev\((.+?)\)", callback_query.data)
    next_match = re.match(r"help_next\((.+?)\)", callback_query.data)
    tutup_match = re.match(r"help_tutup\((.+?)\)", callback_query.data)
    back_match = re.match(r"help_back", callback_query.data)
    SH = await ubot.get_prefix(callback_query.from_user.id)
    language = await ubot.get_language(callback_query.from_user.id)
    top_text = build_help_text(callback_query.from_user, language, SH)

    if mod_match:
        module = mod_match.group(1).replace(" ", "_").lower()
        # Nama tombol berasal dari __MODULE__, sedangkan key HELP_COMMANDS
        # pada beberapa modul tidak selalu identik dengan nama tombol.
        module_key = next(
            (
                key for key, item in HELP_COMMANDS.items()
                if str(key).replace(" ", "_").lower() == module
                or str(getattr(item, "__MODULE__", "")).replace(" ", "_").lower() == module
            ),
            None,
        )
        if module_key is None:
            return await callback_query.answer(
                f"{translate_text(language, 'no_module_found')}: {module}",
                show_alert=True,
            )
        module_obj = HELP_COMMANDS[module_key]
        help_text = module_obj.__HELP__
        if module_key == "translate" or module == "translate":
            help_text = translate_text(language, "translate_help")
        else:
            help_text = await translate_help_text(
                language,
                module_obj.__name__.split(".")[-1],
                help_text,
            )
        text = help_text.format(next((p) for p in SH))
        button = [[InlineKeyboardButton(f"♅ {translate_text(language, 'back')} ♅", callback_data="help_back")]]
        if module == "autopromote":
            button.insert(
                0,
                [
                    InlineKeyboardButton(
                        "🚀 KLIK DISINI",
                        callback_data="buy_ultra",
                    )
                ],
            )
        await callback_query.edit_message_text(
            text=text
            + '\n<blockquote><b>ᴋ ᴀ ᴛ ꜱ ᴜ ᴄ ᴏ ᴅ ᴇ</b></blockquote>',
            reply_markup=InlineKeyboardMarkup(button),
            disable_web_page_preview=True,
        )
    elif prev_match:
        curr_page = int(prev_match.group(1))
        await callback_query.edit_message_text(
            top_text,
            reply_markup=InlineKeyboardMarkup(paginate_modules(curr_page - 1, visible_help_commands(), "help")),
            disable_web_page_preview=True,
        )
    elif next_match:
        next_page = int(next_match.group(1))
        await callback_query.edit_message_text(
            text=top_text,
            reply_markup=InlineKeyboardMarkup(paginate_modules(next_page + 1, visible_help_commands(), "help")),
            disable_web_page_preview=True,
        )
    elif back_match:
        await callback_query.edit_message_text(
            text=top_text,
            reply_markup=InlineKeyboardMarkup(paginate_modules(0, visible_help_commands(), "help")),
            disable_web_page_preview=True,
        )
