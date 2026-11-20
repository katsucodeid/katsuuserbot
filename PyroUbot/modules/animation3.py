import asyncio
import asyncio
from PyroUbot import *

__MODULE__ = "ᴀɴɪᴍᴀsɪ 3"
__HELP__ = """
 <b>⦪ ʙᴀɴᴛᴜᴀɴ ᴜɴᴛᴜᴋ ᴀɴɪᴍᴀsɪ 3 ⦫</b>

<blockquote><b>⎆ Perintah :
ᚗ <code>{0}tank</code>
ᚗ <code>{0}babi</code>
ᚗ <code>{0}anjing</code>
ᚗ <code>{0}bernyanyi</code>
ᚗ <code>{0}santet</code>
ᚗ <code>{0}pelet</code></b></blockquote>
"""

@PY.UBOT("tank")
async def _(client, message):
    await message.edit(
        "█۞███████]▄▄▄▄▄▄▄▄▄▄▃ \n"
        "▂▄▅█████████▅▄▃▂…\n"
        "[███████████████████]\n"
        "◥⊙▲⊙▲⊙▲⊙▲⊙▲⊙▲⊙◤\n",
    )


@PY.UBOT("babi")
async def _(client, message):
    await message.edit(
        "┈┈┏━╮╭━┓┈╭━━━━╮\n"
        "┈┈┃┏┗┛┓┃╭┫Ngok ┃\n"
        "┈┈╰┓▋▋┏╯╯╰━━━━╯\n"
        "┈╭━┻╮╲┗━━━━╮╭╮┈\n"
        "┈┃▎▎┃╲╲╲╲╲╲┣━╯┈\n"
        "┈╰━┳┻▅╯╲╲╲╲┃┈┈┈\n"
        "┈┈┈╰━┳┓┏┳┓┏╯┈┈┈\n"
        "┈┈┈┈┈┗┻┛┗┻┛┈┈┈┈\n",
    )


@PY.UBOT("anjing")
async def _(client, message):
    await message.edit(
        "╥━━━━━━━━╭━━╮━━┳\n"
        "╢╭╮╭━━━━━┫┃▋▋━▅┣\n"
        "╢┃╰┫┈┈┈┈┈┃┃┈┈╰┫┣\n"
        "╢╰━┫┈┈┈┈┈╰╯╰┳━╯┣\n"
        "╢┊┊┃┏┳┳━━┓┏┳┫┊┊┣\n"
        "╨━━┗┛┗┛━━┗┛┗┛━━┻\n",
    )


@PY.UBOT("bernyanyi")
async def _(client, message):
    typew = await message.edit("**Ganteng Doang Gak Bernyanyi (ง˙o˙)ว**")
    await asyncio.sleep(2)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")
    await asyncio.sleep(1)
    await typew.edit("**♪┏(・o･)┛♪┗ ( ･o･) ┓**")
    await asyncio.sleep(1)
    await typew.edit("**♪┗ ( ･o･) ┓♪┏ (・o･) ┛♪**")



PROGRESS_FRAMES = [
    "▎",
    "▍",
    "▌",
    "▊",
    "▉",
    "█",
    "█▎",
    "█▍",
    "█▌",
    "█▊",
    "█▉",
    "██",
    "██▎",
    "██▍",
    "██▌",
    "██▊",
    "██▉",
    "███",
    "███▎",
    "███▍",
    "███▌",
    "███▊",
    "███▉",
    "████",
    "████▎",
    "████▍",
    "████▌",
    "████▊",
    "████▉",
    "█████",
    "█████▎",
    "█████▍",
    "█████▌",
    "█████▊",
    "█████▉",
    "██████",
    "██████▎",
    "██████▍",
    "██████▌",
    "██████▊",
    "██████▉",
    "███████",
    "███████▎",
    "███████▍",
    "███████▌",
    "███████▊",
    "███████▉",
    "████████",
    "████████▎",
    "████████▍",
    "████████▌",
    "████████▊",
    "████████▉",
    "█████████",
    "█████████▎",
    "█████████▍",
    "█████████▌",
    "█████████▊",
    "█████████▉",
    "██████████",
    "██████████▎",
    "██████████▍",
    "██████████▌",
    "██████████▊",
    "██████████▉",
    "███████████",
    "███████████▎",
    "███████████▍",
    "███████████▌",
    "███████████▊",
    "███████████▉",
    "████████████",
    "████████████▎",
    "████████████▍",
    "████████████▌",
    "████████████▊",
    "████████████▉",
    "█████████████",
    "█████████████▎",
    "█████████████▍",
    "█████████████▌",
    "█████████████▊",
    "█████████████▉",
    "██████████████",
    "██████████████▎",
    "██████████████▍",
    "██████████████▌",
    "██████████████▊",
    "██████████████▉",
    "███████████████",
    "███████████████▎",
    "███████████████▍",
    "███████████████▌",
    "███████████████▊",
    "███████████████▉",
    "████████████████",
    "████████████████▎",
    "████████████████▍",
    "████████████████▌",
    "████████████████▌",
]


async def pelet_santet_animation(message, command, action, result):
    typew = await message.edit(f"`Mengaktifkan Perintah {command} Online....`")
    await asyncio.sleep(2)
    await typew.edit("`Mencari Nama Orang Ini...`")
    await asyncio.sleep(1)
    await typew.edit(f"`{action} Online Segera Dilakukan`")
    await asyncio.sleep(1)
    await typew.edit("0%")
    for number, frame in enumerate(PROGRESS_FRAMES, start=1):
        await typew.edit(f"{number}%   {frame}")
        await asyncio.sleep(0.03)
    await asyncio.sleep(1)
    await typew.edit(f"`Target Berhasil {result} Online 🥴`")


@PY.UBOT("santet")
async def _(client, message):
    await pelet_santet_animation(message, "Santet", "Santet", "Tersantet")


@PY.UBOT("pelet")
async def _(client, message):
    await pelet_santet_animation(message, "Pelet", "Pelet", "Terpelet")
