from pyrogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from PyroUbot import *


FLOOD = {}
MSG_ID = {}
PM_TEXT = """
<blockquote>🙋🏻‍♂halo {mention} ada yang bisa saya bantu?

perkenalkan saya adalah pm-security disini
silahkan tunggu majikan saya membalas pesan mu ini ya
jangan spam ya atau anda akan di blokir secara otomatis

⚠peringatan: {warn} hati-hati</blockquote>
"""


SELLER_KEYWORDS = {
    "harga": {"harga", "price", "biaya", "berapa"},
    "testimoni": {"testimoni", "testimonial", "review", "bukti"},
    "pembayaran": {"pembayaran", "payment", "bayar", "qris", "dana", "ovo", "gopay", "transfer"},
    "produk": {"produk", "item", "jasa", "layanan", "paket", "catalog", "katalog", "pricelist"},
}


async def build_seller_auto_reply(client, message_text: str):
    text = (message_text or "").lower()
    if not text:
        return None

    matched = set()
    for key, words in SELLER_KEYWORDS.items():
        if any(word in text for word in words):
            matched.add(key)

    if not matched:
        return None

    store_name = await get_vars(client.me.id, "SELLER_STORE_NAME") or "Toko Kami"
    contact = await get_vars(client.me.id, "SELLER_CONTACT") or "Belum diset"
    payment = await get_vars(client.me.id, "SELLER_PAYMENT") or "Belum diset"
    raw_items = await get_vars(client.me.id, "SELLER_PRICE_ITEMS") or ""

    items = []
    for row in raw_items.split("\n"):
        parts = row.split("||", 2)
        if len(parts) == 3:
            items.append(parts)

    lines = [f"<blockquote><b>🛍 {store_name}</b>"]

    if "harga" in matched or "produk" in matched:
        if items:
            lines.append("\n<b>📦 Produk & Harga:</b>")
            for i, (name, price, _) in enumerate(items[:5], start=1):
                lines.append(f"{i}. <b>{name}</b> — {price}")
            if len(items) > 5:
                lines.append(f"... dan {len(items) - 5} item lainnya")
        else:
            lines.append("\n<b>📦 Produk & Harga:</b> belum tersedia, silakan hubungi admin.")

    if "testimoni" in matched:
        lines.append("\n<b>⭐ Testimoni:</b> untuk bukti/testimoni terbaru silakan chat admin.")

    if "pembayaran" in matched:
        lines.append(f"\n<b>💳 Pembayaran:</b> {payment}")

    lines.append(f"\n<b>📞 Kontak Admin:</b> {contact}")
    lines.append("</blockquote>")
    return "\n".join(lines)


def format_pm_text(text, mention, warning):
    """Format placeholder PMPermit without preventing a reply on bad custom text."""
    try:
        return text.format(mention=mention, warn=warning)
    except (IndexError, KeyError, ValueError):
        return text


__MODULE__ = "ᴘᴍᴘᴇʀᴍɪᴛ"
__HELP__ = """
<blockquote>Bantuan Untuk Pmpermit

perintah : <code>{0}pmpermit</code> query > on or off
    mengaktifkan atau menonaktifkan pm permit

perintah : <code>{0}ok</code>
    mengizinkan seseoranh untuk pm anda

perintah : <code>{0}no</code>
    menolak seseorang untuk pm anda

perintah : <code>{0}setpm</code>
query: |pic |text |limit
    mengatur configuration pada pm_permit

contoh setpm pic via reply:
    reply foto lalu kirim <code>{0}setpm pic reply</code>

contoh menggunakan button  : <a href='https://t.me/halopyrogram/172'>tutorial</a>

contoh menggunakan gambar yang benar  : <a href='https://t.me/halopyrogram/192'>tutorial</a>

contoh menggunakan warning 
    command : setpm limit 5</blockquote>
"""


@PY.NO_CMD_UBOT("PMPERMIT", ubot)
async def _(client, message):
    DEVS = [1825618929, 1831850761]
    user = message.from_user
    if not user or user.id in DEVS:
        return
    pm_on = await get_vars(client.me.id, "PMPERMIT")
    if pm_on:
        if user.id in MSG_ID:
            await delete_old_message(message, MSG_ID.get(user.id, 0))
        check = await get_pm_id(client.me.id)
        if user.id not in check:
            if user.id in FLOOD:
                FLOOD[user.id] += 1
            else:
                FLOOD[user.id] = 1
            pm_limit = await get_vars(client.me.id, "PM_LIMIT") or "5"
            try:
                if FLOOD[user.id] > int(pm_limit):
                    del FLOOD[user.id]
                    await message.reply(
                        "sudah diingatkan jangan spam, sekarang Anda diblokir."
                    )
                    return await client.block_user(user.id)
            except ValueError:
                await set_vars(client.me.id, "PM_LIMIT", "5")
            pm_msg = await get_vars(client.me.id, "PM_TEXT") or PM_TEXT
            seller_reply = await build_seller_auto_reply(client, message.text or message.caption or "")
            if seller_reply:
                await message.reply(seller_reply, disable_web_page_preview=True)
            pm_pic = await get_vars(client.me.id, "PM_PIC")
            media_type = await get_vars(client.me.id, "PM_MEDIA_TYPE")
            rpk = f"[{user.first_name} {user.last_name or ''}](tg://user?id={user.id})"
            peringatan = f"{FLOOD[user.id]} / {pm_limit}"
            buttons, pm_text = pmpermit_button(pm_msg)
            caption = format_pm_text(pm_text, rpk, peringatan)

            if pm_pic:
                try:
                    if media_type == "video" or str(pm_pic).lower().split("?", 1)[0].endswith(".mp4"):
                        msg = await message.reply_video(pm_pic, caption=caption, reply_markup=buttons)
                    else:
                        msg = await message.reply_photo(pm_pic, caption=caption, reply_markup=buttons)
                except Exception:
                    # An expired file ID or invalid URL must not stop PMPermit.
                    msg = await message.reply(
                        caption,
                        reply_markup=buttons,
                        disable_web_page_preview=True,
                    )
            else:
                msg = await message.reply(
                    caption,
                    reply_markup=buttons,
                    disable_web_page_preview=True,
                )
            MSG_ID[user.id] = msg.id


@PY.UBOT("setpm")
@PY.TOP_CMD
async def _(client, message):
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)
    if len(message.command) < 3:
        if (
            len(message.command) == 2
            and message.command[1].lower() == "pic"
            and message.reply_to_message
            and (
                message.reply_to_message.photo
                or (
                    message.reply_to_message.document
                    and (
                        message.reply_to_message.document.mime_type or ""
                    ).startswith("image/")
                )
            )
        ):
            reply_media = message.reply_to_message.photo or message.reply_to_message.document
            await set_vars(client.me.id, "PM_PIC", reply_media.file_id)
            await set_vars(client.me.id, "PM_MEDIA_TYPE", "photo")
            return await message.reply(f"{brhsl}pmpermit berhasil disetting (pakai gambar reply)")
        return await message.reply(
            f"{ggl}{message.text.split()[0]} [query] [value]"
        )
    query = {"limit": "PM_LIMIT", "text": "PM_TEXT", "pic": "PM_PIC"}
    if message.command[1].lower() not in query:
        return await message.reply(f"{ggl}query yang di masukkan tidak valid")
    query_str = message.text.split(None, 2)[1]
    value_str = message.text.split(None, 2)[2]
    if query_str.lower() == "pic" and value_str.lower() == "reply":
        if not message.reply_to_message:
            return await message.reply(f"{ggl}balas gambar dulu lalu gunakan <code>{client.get_prefix()}setpm pic reply</code>")
        reply_media = message.reply_to_message.photo or (
            message.reply_to_message.document
            if message.reply_to_message.document
            and (message.reply_to_message.document.mime_type or "").startswith("image/")
            else None
        )
        if not reply_media:
            return await message.reply(f"{ggl}reply harus berupa foto/gambar")
        value_str = reply_media.file_id
    value = query[query_str]
    if value_str.lower() == "none":
        value_str = False
    if query_str.lower() == "pic":
        await set_vars(client.me.id, "PM_MEDIA_TYPE", False if value_str is False else "photo")
    await set_vars(client.me.id, value, value_str)
    return await message.reply(
        f"{brhsl}pmpermit berhasil disetting"
    )


@PY.UBOT("pmpermit")
@PY.TOP_CMD
async def _(client, message):
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)
    if len(message.command) < 2:
        return await message.reply(
            f"{ggl}{message.text.split()[0]} [on/off]"
        )

    toggle_options = {"off": False, "on": True}
    toggle_option = message.command[1].lower()

    if toggle_option not in toggle_options:
        return await message.reply(f"{ggl}opsi tidak valid. Harap gunakan 'on' atau 'off'.")

    value = toggle_options[toggle_option]
    text = "diaktifkan" if value else "dinonaktifkan"

    await set_vars(client.me.id, "PMPERMIT", value)
    await message.reply(f"{brhsl}pmpermit berhasil {text}")


@PY.UBOT("ok|terima")
@PY.TOP_CMD
@PY.PRIVATE
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    brhsl = await EMO.BERHASIL(client)
    user = message.chat
    rpk = f"[{user.first_name} {user.last_name or ''}](tg://user?id={user.id})"
    vars = await get_pm_id(client.me.id)
    if user.id not in vars:
        await add_pm_id(client.me.id, user.id)
        return await message.reply(f"{brhsl}baiklah, {rpk} telah diterima")
    else:
        return await message.reply(f"{brhsl}{rpk} sudah diterima")


@PY.UBOT("no|tolak")
@PY.TOP_CMD
@PY.PRIVATE
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    user = message.chat
    rpk = f"[{user.first_name} {user.last_name or ''}](tg://user?id={user.id})"
    vars = await get_pm_id(client.me.id)
    if user.id not in vars:
        await message.reply(f"{ggl}🙏🏻 maaf ⁣{rpk} anda telah diblokir")
        return await client.block_user(user.id)
    else:
        await remove_pm_id(client.me.id, user.id)
        return await message.reply(
            f"{ggl}🙏🏻 maaf {rpk} anda telah ditolak untuk menghubungi akun ini lagi"
        )

@PY.UBOT("pmtutorial|pmptutorial|pmtutor")
@PY.TOP_CMD
async def _(client, message):
    text = (
        "<blockquote><b>Tutorial Lengkap PMPermit</b>\n\n"
        "1. Aktifkan fitur: <code>{p}pmpermit on</code>\n"
        "2. Matikan fitur: <code>{p}pmpermit off</code>\n"
        "3. Atur limit spam: <code>{p}setpm limit 5</code>\n"
        "4. Atur teks PM: <code>{p}setpm text Halo {{mention}} | warning {{warn}}</code>\n"
        "5. Atur gambar PM (link): <code>{p}setpm pic https://contoh-link-gambar.jpg</code>\n"
        "6. Atur gambar PM (reply): balas foto lalu <code>{p}setpm pic reply</code>\n"
        "7. Hapus gambar PM: <code>{p}setpm pic none</code>\n"
        "8. Terima user di PM: <code>{p}ok</code>\n"
        "9. Tolak / blok user: <code>{p}no</code>\n\n"
        "<b>Tutorial Tombol PMPermit</b>\n"
        "Tambahkan tombol di akhir text dengan format: \n"
        "<code>~>Nama_Button:https://link Nama2:https://link2</code>\n\n"
        "Contoh lengkap:\n"
        "<code>{p}setpm text Halo {{mention}} tunggu balasan owner ya.\n~>Channel:https://t.me/namachannel Owner:https://t.me/username</code>\n\n"
        "<b>Catatan PM_PIC:</b> link wajib direct image/video (.jpg/.png/.mp4).\n"
        "</blockquote>"
    ).format(p=client.get_prefix())
    await message.reply(text, disable_web_page_preview=True)


def pmpermit_button(message_text):
    """Return PM text and optional URL button rows from the configured suffix."""
    text, separator, button_text = message_text.partition("~>")
    if not separator:
        return None, text.strip()

    keyboard = []
    for raw in button_text.split():
        if ":" not in raw:
            continue
        label, url = raw.split(":", 1)
        if not label or not url:
            continue
        keyboard.append([InlineKeyboardButton(label.replace("_", " "), url=url)])
    return (InlineKeyboardMarkup(keyboard) if keyboard else None), text.strip()


async def delete_old_message(message, msg_id):
    try:
        await message._client.delete_messages(message.chat.id, msg_id)
    except:
        pass


async def send_log(client, chat_id, message, message_text, msg):
    try:
        await client.send_message(chat_id, message_text, disable_web_page_preview=True)
        await message.forward(chat_id)
    except Exception as error:
        print(f"{msg} ERROR: GAGAL MENERUSKAN PESAN")

@PY.UBOT("logs")
@PY.TOP_CMD
async def _(client, message):
    brhsl = await EMO.BERHASIL(client)
    ggl = await EMO.GAGAL(client)
    if len(message.command) < 2:
        return await message.reply(
            f"{ggl}{message.text.split()[0]} [on/off]"
        )

    query = {"on": True, "off": False, "none": False}
    command = message.command[1].lower()

    if command not in query:
        return await message.reply(f"{ggl}opsi tidak valid!!")

    value = query[command]

    await set_vars(client.me.id, "ON_LOGS", value)
    return await message.reply(
        f"{brhsl}LOGS berhasil disetting ke: {value}"
    )


@PY.NO_CMD_UBOT("LOGS_GROUP", ubot)
async def _(client, message):
    on_logs = await get_vars(client.me.id, "ON_LOGS")
    if on_logs:
        user_link = f"{message.from_user.first_name} {message.from_user.last_name or ''}"
        message_link = message.link
        message_text = f"""
🤖 ada pesan masuk dari {message.chat.title} 
👤 pengguna : {message.from_user.first_name} 
🗯 pesan : {message.text}
"""
        await bot.send_message(
            client.me.id,
            message_text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("grup", url=f"{message_link}")],
            ]))
