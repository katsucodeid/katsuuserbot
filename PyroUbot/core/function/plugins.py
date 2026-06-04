import importlib
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from PyroUbot import bot, ubot
from PyroUbot.core.helpers import PY
from PyroUbot.modules import loadModule
from PyroUbot.core.database import *
from PyroUbot.config import OWNER_ID
from platform import python_version
from pyrogram import __version__
HELP_COMMANDS = {}
FAILED_MODULES = {}


async def loadPlugins():
    modules = loadModule()
    HELP_COMMANDS.clear()
    FAILED_MODULES.clear()

    for mod in modules:
        try:
            imported_module = importlib.import_module(f"PyroUbot.modules.{mod}")
        except Exception as error:
            FAILED_MODULES[mod] = f"{type(error).__name__}: {error}"
            print(f"[WARNING] Modul {mod} gagal dimuat: {FAILED_MODULES[mod]}")
            continue

        module_name = getattr(imported_module, "__MODULE__", "").replace(" ", "_").lower()
        if module_name:
            HELP_COMMANDS[module_name] = imported_module

    print("[🤖 PYROUBOT 🤖] [✴️ USERBOT BERHASIL DIAKTIFKAN ✴️]")
    failed_text = ""
    if FAILED_MODULES:
        failed_text = f"\n<b>⟣ ɢᴀɢᴀʟ ᴅɪᴍᴜᴀᴛ: {len(FAILED_MODULES)}</b>"

    await bot.send_message(OWNER_ID, 
       f"""                    
<b>᪣ ᴜsᴇʀʙᴏᴛ ʙᴇʀʜᴀsɪʟ ᴅɪᴀᴋᴛɪꜰᴋᴀɴ</b>

<b>⟣ ᴍᴏᴅᴜʟᴇs: {len(HELP_COMMANDS)}</b>{failed_text}
<b>⟣ ᴘʏᴛʜᴏɴ: {python_version()}</b>
<b>⟣ ᴘʏʀᴏɢʀᴀᴍ: {__version__}</b>

<b>⟣ ᴜsᴇʀʙᴏᴛ: {len(ubot._ubot)}</b>
""",
   reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("⳹  ʟɪꜱᴛ ᴜꜱᴇʀʙᴏᴛ ⳼", callback_data="cek_ubot"),
                ],
            ]
        ),
                          )
    
@PY.CALLBACK("0_cls")
async def _(client, callback_query):
    await callback_query.message.delete()
