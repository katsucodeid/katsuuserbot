# import uvloop

# uvloop.install()

import asyncio
import logging
import os
import re

try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from pyrogram import Client, filters
from pyrogram.enums import ParseMode 
from pyrogram.handlers import CallbackQueryHandler, MessageHandler, ChatMemberUpdatedHandler
from pyrogram.types import Message
from pytgcalls import PyTgCalls
from pytgcalls import filters as fl
from pyromod import listen
from PyroUbot.config import *
from aiohttp import ClientSession

class ConnectionHandler(logging.Handler):
    def emit(self, record):
        for X in ["OSError", "TimeoutError"]:
            if X in record.getMessage():
                os.system(f"kill -9 {os.getpid()} && python3 -m PyroUbot")

logger = logging.getLogger()
logger.setLevel(logging.ERROR)

formatter = logging.Formatter("[%(levelname)s] - %(name)s - %(message)s", "%d-%b %H:%M")
stream_handler = logging.StreamHandler()

stream_handler.setFormatter(formatter)
connection_handler = ConnectionHandler()

logger.addHandler(stream_handler)
logger.addHandler(connection_handler)
logging.getLogger("pytgcalls").setLevel(logging.WARNING)

aiosession = None

async def init_aiohttp_session():
    global aiosession
    if aiosession is None:
        aiosession = ClientSession()

class Bot(Client):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_message(self, filters=None, group=-1):
        def decorator(func):
            self.add_handler(MessageHandler(func, filters), group)
            return func

        return decorator

    def on_callback_query(self, filters=None, group=-1):
        def decorator(func):
            self.add_handler(CallbackQueryHandler(func, filters), group)
            return func

        return decorator

    async def start(self):
        await super().start()

class Ubot(Client):
    __module__ = "pyrogram.client"
    _ubot = []
    _prefix = {}
    _get_my_id = []
    _translate = {}
    _language = {}
    _message_handlers = []
    _chat_member_updated_handlers = []
    _get_my_peer = {}

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.call_py = PyTgCalls(self)

    def on_message(self, filters=None, group=-1):
        def decorator(func):
            handler_data = (func, filters, group)
            if handler_data not in self._message_handlers:
                self._message_handlers.append(handler_data)
            for ub in self._ubot:
                ub.add_handler(MessageHandler(func, filters), group)
            return func

        return decorator

    def on_chat_member_updated(self, filters=None, group=-1):
        """Register chat-member updates for every connected userbot account."""
        def decorator(func):
            handler_data = (func, filters, group)
            if handler_data not in self._chat_member_updated_handlers:
                self._chat_member_updated_handlers.append(handler_data)
            for ub in self._ubot:
                ub.add_handler(ChatMemberUpdatedHandler(func, filters), group)
            return func

        return decorator

    def set_prefix(self, user_id, prefix):
        self._prefix[user_id] = prefix
    
    async def get_prefix(self, user_id):
        return self._prefix.get(user_id, ["."])

    def _language_cache_key(self, user_id, scope="ubot"):
        return f"{scope}:{int(user_id)}"

    def set_language_cache(self, user_id, language, scope="ubot"):
        self._language[self._language_cache_key(user_id, scope)] = language

    async def get_language(self, user_id, scope="ubot"):
        key = self._language_cache_key(user_id, scope)
        if key not in self._language:
            self._language[key] = await get_lang(user_id, scope=scope)
        return self._language.get(key, "id")

    def cmd_prefix(self, cmd):
        command_re = re.compile(r"([\"'])(.*?)(?<!\\)\1|(\S+)")

        async def func(_, client, message):
            if message.text:
                text = message.text.strip().encode("utf-8").decode("utf-8")
                username = client.me.username or ""
                prefixes = await self.get_prefix(client.me.id)

                if not text:
                    return False

                for prefix in prefixes:
                    if not text.startswith(prefix):
                        continue

                    without_prefix = text[len(prefix):]

                    for command in cmd.split("|"):
                        if not re.match(
                            rf"^(?:{command}(?:@?{username})?)(?:\s|$)",
                            without_prefix,
                            flags=re.IGNORECASE | re.UNICODE,
                        ):
                            continue

                        without_command = re.sub(
                            rf"{command}(?:@?{username})?\s?",
                            "",
                            without_prefix,
                            count=1,
                            flags=re.IGNORECASE | re.UNICODE,
                        )
                        message.command = [command] + [
                            re.sub(r"\\([\"'])", r"\1", m.group(2) or m.group(3) or "")
                            for m in command_re.finditer(without_command)
                        ]

                        return True

                return False

        return filters.create(func)

    async def start(self):
        await super().start()
        await self.call_py.start()
        handler = await get_pref(self.me.id)
        if handler:
            self._prefix[self.me.id] = handler
        else:
            self._prefix[self.me.id] = ["."]
        self._ubot.append(self)
        self._get_my_id.append(self.me.id)
        for func, message_filters, group in self._message_handlers:
            self.add_handler(MessageHandler(func, message_filters), group)
        for func, member_filters, group in self._chat_member_updated_handlers:
            self.add_handler(ChatMemberUpdatedHandler(func, member_filters), group)
        self._translate[self.me.id] = "id"
        self.set_language_cache(self.me.id, await get_lang(self.me.id, scope="ubot"), scope="ubot")
        print(f"[INFO] - ({self.me.id}) - STARTED")


bot = Bot(
    name="bot",
    bot_token=BOT_TOKEN,
    api_id=API_ID,
    api_hash=API_HASH,
    in_memory=True,
)

ubot = Ubot(name="ubot")

from PyroUbot.core.database import *
from PyroUbot.core.function import *
from PyroUbot.core.helpers import *
