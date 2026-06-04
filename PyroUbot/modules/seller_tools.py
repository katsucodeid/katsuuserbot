from PyroUbot import *

__MODULE__ = "sᴇʟʟᴇʀ"
__HELP__ = """
<blockquote><b>Fitur Seller Telegram</b>

<code>{0}setstore [nama toko]</code>
  Mengatur nama toko.

<code>{0}setpay [metode pembayaran]</code>
  Mengatur daftar pembayaran (contoh: DANA, OVO, QRIS).

<code>{0}setcontact [kontak]</code>
  Mengatur kontak admin/CS.

<code>{0}addprice [nama produk] | [harga] | [deskripsi]</code>
  Menambah item pricelist.

<code>{0}delprice [nomor item]</code>
  Menghapus item pricelist berdasarkan nomor.

<code>{0}clearprice</code>
  Menghapus semua item pricelist.

<code>{0}pricelist</code>
  Menampilkan pricelist siap kirim ke customer.

<code>{0}catalog</code>
  Alias dari <code>pricelist</code>.
</blockquote>
"""


def _parse_items(raw: str):
    items = []
    if not raw:
        return items
    for row in raw.split("\n"):
        parts = row.split("||", 2)
        if len(parts) == 3:
            items.append(parts)
    return items


def _serialize_items(items):
    return "\n".join(["||".join(i) for i in items])


@PY.UBOT("setstore")
@PY.TOP_CMD
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    ok = await EMO.BERHASIL(client)
    if len(message.command) < 2:
        return await message.reply(f"{ggl}contoh: {message.text.split()[0]} Novashop")
    value = message.text.split(None, 1)[1]
    await set_vars(client.me.id, "SELLER_STORE_NAME", value)
    await message.reply(f"{ok}nama toko disimpan: <b>{value}</b>")


@PY.UBOT("setpay")
@PY.TOP_CMD
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    ok = await EMO.BERHASIL(client)
    if len(message.command) < 2:
        return await message.reply(f"{ggl}contoh: {message.text.split()[0]} DANA, OVO, QRIS")
    value = message.text.split(None, 1)[1]
    await set_vars(client.me.id, "SELLER_PAYMENT", value)
    await message.reply(f"{ok}metode pembayaran disimpan")


@PY.UBOT("setcontact")
@PY.TOP_CMD
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    ok = await EMO.BERHASIL(client)
    if len(message.command) < 2:
        return await message.reply(f"{ggl}contoh: {message.text.split()[0]} @admin")
    value = message.text.split(None, 1)[1]
    await set_vars(client.me.id, "SELLER_CONTACT", value)
    await message.reply(f"{ok}kontak toko disimpan")


@PY.UBOT("addprice")
@PY.TOP_CMD
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    ok = await EMO.BERHASIL(client)
    if "|" not in message.text:
        return await message.reply(
            f"{ggl}format: {message.text.split()[0]} Nama Produk | Harga | Deskripsi"
        )
    payload = message.text.split(None, 1)[1] if len(message.command) > 1 else ""
    parts = [x.strip() for x in payload.split("|", 2)]
    if len(parts) < 3 or not all(parts):
        return await message.reply(f"{ggl}format tidak valid")

    raw_items = await get_vars(client.me.id, "SELLER_PRICE_ITEMS") or ""
    items = _parse_items(raw_items)
    items.append(parts)
    await set_vars(client.me.id, "SELLER_PRICE_ITEMS", _serialize_items(items))
    await message.reply(f"{ok}item pricelist ditambahkan (total: {len(items)})")


@PY.UBOT("delprice")
@PY.TOP_CMD
async def _(client, message):
    ggl = await EMO.GAGAL(client)
    ok = await EMO.BERHASIL(client)
    if len(message.command) < 2 or not message.command[1].isdigit():
        return await message.reply(f"{ggl}contoh: {message.text.split()[0]} 2")
    idx = int(message.command[1]) - 1
    raw_items = await get_vars(client.me.id, "SELLER_PRICE_ITEMS") or ""
    items = _parse_items(raw_items)
    if idx < 0 or idx >= len(items):
        return await message.reply(f"{ggl}nomor item tidak ditemukan")
    removed = items.pop(idx)
    await set_vars(client.me.id, "SELLER_PRICE_ITEMS", _serialize_items(items))
    await message.reply(f"{ok}item dihapus: <b>{removed[0]}</b>")


@PY.UBOT("clearprice")
@PY.TOP_CMD
async def _(client, message):
    ok = await EMO.BERHASIL(client)
    await set_vars(client.me.id, "SELLER_PRICE_ITEMS", "")
    await message.reply(f"{ok}semua item pricelist dihapus")


@PY.UBOT("pricelist|catalog")
@PY.TOP_CMD
async def _(client, message):
    store_name = await get_vars(client.me.id, "SELLER_STORE_NAME") or "Toko Saya"
    contact = await get_vars(client.me.id, "SELLER_CONTACT") or "Belum diset"
    payment = await get_vars(client.me.id, "SELLER_PAYMENT") or "Belum diset"
    raw_items = await get_vars(client.me.id, "SELLER_PRICE_ITEMS") or ""
    items = _parse_items(raw_items)

    lines = [
        f"<blockquote><b>🛍 {store_name}</b>",
        "",
        "<b>📦 Pricelist:</b>",
    ]

    if items:
        for i, (name, price, desc) in enumerate(items, start=1):
            lines.append(f"{i}. <b>{name}</b>")
            lines.append(f"   💰 {price}")
            lines.append(f"   📝 {desc}")
    else:
        lines.append("Belum ada item, tambahkan dengan perintah <code>addprice</code>.")

    lines.extend([
        "",
        f"<b>💳 Pembayaran:</b> {payment}",
        f"<b>📞 Kontak:</b> {contact}",
        "</blockquote>",
    ])
    await message.reply("\n".join(lines), disable_web_page_preview=True)
