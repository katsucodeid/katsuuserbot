import os
import platform
import subprocess
import sys
import traceback
from datetime import datetime
from io import BytesIO, StringIO
from PyroUbot.config import OWNER_ID
import psutil
from PyroUbot import *



__MODULE__ = "updater"
__HELP__ = """
<blockquote><b>『 ʙᴀɴᴛᴜᴀɴ ᴜᴘᴅᴀᴛᴇʀ 』</b>

• <b>ᴘᴇʀɪɴᴛᴀʜ OWNER:</b> <code>{0}update</code>
  └ menjalankan <code>git pull</code>, menampilkan hasil update, lalu restart bot jika ada perubahan.
• <b>BOT:</b> <code>/update</code>
  └ update lewat bot utama untuk owner.
</blockquote>
"""
async def ngentod(client, message):
    out = subprocess.check_output(["git", "pull"]).decode("UTF-8")
    if "Already up to date." in str(out):
        return await message.reply(out, quote=True)
    elif int(len(str(out))) > 4096:
        await send_large_output(message, out)
    else:
        await message.reply(f"```{out}```", quote=True)
    os.execl(sys.executable, sys.executable, "-m", "PyroUbot")

@PY.BOT("update")
@PY.OWNER
async def _(c, m):
    await ngentod(c, m)


@PY.UBOT("update")
@PY.OWNER
async def _(c, m):
    await ngentod(c, m)