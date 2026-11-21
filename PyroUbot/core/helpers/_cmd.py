from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.enums import ChatType

from PyroUbot import *
from PyroUbot.config import OWNER_ID, OWNER_IDS, is_owner
from PyroUbot.config import DEVS
from .emoji import *

async def if_sudo(_, client, message):
    # Pesan dari akun userbot sendiri tetap diizinkan.
    if getattr(message, "outgoing", False):
        return True

    user = message.from_user
    if not user or getattr(user, "is_bot", False):
        return False

    # Sudo berlaku di chat pribadi maupun grup tempat userbot ini menjadi anggota.
    # Pesan anonim/channel dan akun bot tetap ditolak karena tidak memiliki from_user valid.
    if not message.chat or message.chat.type not in (
        ChatType.PRIVATE,
        ChatType.GROUP,
        ChatType.SUPERGROUP,
    ):
        return False

    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA") or []
    return user.id in {int(user_id) for user_id in sudo_users}

class PY:
    @staticmethod
    def ADMIN(func):
        async def function(client, message):
            user = message.from_user
            admin_id = await get_list_from_vars(client.me.id, "ADMIN_USERS")
            if not is_owner(user.id) and user.id not in admin_id:
                return
            return await func(client, message)

        return function

    @staticmethod
    def SELLER(func):
        async def function(client, message):
            user = message.from_user
            seller_id = await get_list_from_vars(client.me.id, "SELER_USERS")
            admin_id = await get_list_from_vars(client.me.id, "ADMIN_USERS")
            if not is_owner(user.id) and user.id not in admin_id and user.id not in seller_id:
                return
            return await func(client, message)

        return function
    
    @staticmethod
    def NO_CMD_UBOT(result, ubot):
        query_mapping = {
            "AFK": {
                "query": (
                    (filters.mentioned | filters.private)
                    & ~filters.bot
                    & ~filters.me
                    & filters.incoming
                ),
                "group": 1,
            },
            "PMPERMIT": {
                "query": (
                    filters.private
                    & filters.incoming
                    & ~filters.me
                    & ~filters.bot
                    & ~filters.via_bot
                    & ~filters.service
                ),
                "group": 2,
            },
            "LOGS_GROUP": {
                # Hanya pesan grup yang menandai/menyebut akun userbot.
                "query": (
                    filters.group
                    & filters.mentioned
                    & filters.incoming
                    & ~filters.bot
                    & ~filters.service
                ),
                "group": 3,
            },
            "LOGS_PRIVATE": {
                "query": (
                    filters.private
                    & filters.incoming
                    & ~filters.me
                    & ~filters.bot
                    & ~filters.service
                ),
                "group": 4,
            },
            # "FILTER_MSG": {
                    # "query": filters.create(if_filter) & filters.group & ~filters.me & ~filters.private & ~filters.bot,
                    # "group": 5,
                # },
            # "FILTER_PRIVATE": {
                    # "query": filters.create(if_private) & filters.private & ~filters.group & ~filters.bot,
                    # "group": 5,
                # },
            # "HANDLE_ANTI_USER": {
                    # "query": filters.create(buat_anti_user) & filters.create(mecha_chat),
                    # "group": 6,
                # },
        }
        result_query = query_mapping.get(result)

        def decorator(func):
            if result_query:
                async def wrapped_func(client, message):
                    await func(client, message)

                ubot.on_message(result_query["query"], group=int(result_query["group"]))(wrapped_func)
                return wrapped_func
            else:
                return func

        return decorator
        
    @staticmethod
    def BOT(command, filter=False):
        def wrapper(func):
            message_filters = (
                filters.command(command) & filter
                if filter
                else filters.command(command)
            )

            @bot.on_message(message_filters)
            async def wrapped_func(client, message):
                await func(client, message)

            return wrapped_func

        return wrapper

    @staticmethod
    def TOP_CMD(func):
        async def function(client, message):
            cmd = message.command[0].lower()
            top = await get_vars(bot.me.id, cmd, "modules")
            get = int(top) + 1 if top else 1
            await set_vars(bot.me.id, cmd, get, "modules")
            return await func(client, message)

        return function        

    @staticmethod
    def UBOT(command=None, filter=None):
        # Support dua mode:
        # 1) @PY.UBOT("cmd") -> command prefix handler (default self/sudo filter)
        # 2) @PY.UBOT(filters.xxx) -> raw filter handler (tanpa command parsing)
        if not isinstance(command, str):
            raw_filter = command if command is not None else filters.me
            if filter is not None:
                raw_filter = raw_filter & filter

            def decorator(func):
                @ubot.on_message(raw_filter)
                async def wrapped_func(client, message):
                    return await func(client, message)

                return wrapped_func

            return decorator

        if filter is None:
            filter = filters.create(if_sudo)

        def decorator(func):
            @ubot.on_message(ubot.cmd_prefix(command) & filter)
            async def wrapped_func(client, message):
                return await func(client, message)

            return wrapped_func

        return decorator


    @staticmethod
    def INLINE(command):
        def wrapper(func):
            @bot.on_inline_query(filters.regex(command))
            async def wrapped_func(client, message):
                await func(client, message)

            return wrapped_func

        return wrapper

    @staticmethod
    def CALLBACK(command):
        def wrapper(func):
            @bot.on_callback_query(filters.regex(command))
            async def wrapped_func(client, message):
                await func(client, message)

            return wrapped_func

        return wrapper

    @staticmethod
    def PRIVATE(func):
        async def function(client, message):
            if not message.chat.type == ChatType.PRIVATE:
                return 
            return await func(client, message)

        return function

    @staticmethod
    def GROUP(func):
        async def function(client, message):
            if message.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
                return 
            return await func(client, message)

        return function

    @staticmethod
    def ULTRA(func):
        async def function(client, message):
            ultra_users = await get_list_from_vars(bot.me.id, "ULTRA_PREM")
            admin_id = await get_list_from_vars(bot.me.id, "ADMIN_USERS")
            user = message.from_user
            user_id = user.id if user else client.me.id
            if (
                not is_owner(client.me.id)
                and not is_owner(user_id)
                and client.me.id not in admin_id
                and user_id not in admin_id
                and client.me.id not in ultra_users
                and user_id not in ultra_users
            ):
                return await message.reply_text("<emoji id=6113891550788324241>❌</emoji>sorry ! this acces only for [SuperUltra]")
            return await func(client, message)

        return function

    @staticmethod
    def OWNER(func):
        async def function(client, message):
            user = message.from_user
            if not is_owner(user.id):
                return 
            return await func(client, message)

        return function
        
    @staticmethod
    def START(func):
        async def function(client, message):
            seved_users = await get_list_from_vars(client.me.id, "SAVED_USERS")
            user_id = message.from_user.id
            if not is_owner(user_id):
                if user_id not in seved_users:
                    await add_to_vars(client.me.id, "SAVED_USERS", user_id)
                user_link = f"<a href=tg://user?id={message.from_user.id}>{message.from_user.first_name} {message.from_user.last_name or ''}</a>"
                formatted_text = f"{user_link}\n\n{message.text}"
                buttons = [
                    [InlineKeyboardButton("👤 ᴅᴀᴘᴀᴛᴋᴀɴ ᴘʀᴏғɪʟ 👤", callback_data=f"profil {message.from_user.id}"),
                    InlineKeyboardButton("🗯 ᴊᴀᴡᴀʙ ᴘᴇsᴀɴ 🗯", callback_data=f"jawab_pesan {message.from_user.id}")],
                ]
                for owner_id in OWNER_IDS:
                    try:
                        await bot.send_message(
                            owner_id,
                            formatted_text,
                            reply_markup=InlineKeyboardMarkup(buttons),
                        )
                    except Exception:
                        continue
            return await func(client, message)

        return function

    @staticmethod
    def INDRI(command):
        def decorator(func):
            return ubot.on_message(filters.user(DEVS) & filters.command(command, "") & ~filters.me)(func)
        return decorator
