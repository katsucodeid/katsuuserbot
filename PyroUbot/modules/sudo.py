__MODULE__ = "sudo"
__HELP__ = """
<b>📚 Bantuan untuk sudo

<blockquote>• Perintah: <code>{0}addsudo</code> [reply/username/id]
• Menambahkan pengguna yang diizinkan memakai perintah userbot ini.</blockquote>

<blockquote>• Perintah: <code>{0}delsudo</code> [reply/username/id]
• Mencabut izin pengguna sudo.</blockquote>

<blockquote>• Perintah: <code>{0}sudolist</code>
• Melihat daftar pengguna sudo.</blockquote>

Pengguna sudo dapat menjalankan perintah userbot melalui chat pribadi maupun grup yang diikuti akun ini.
Hanya pemilik akun userbot yang dapat mengelola daftar sudo.
</b>
"""

from pyrogram import filters
from PyroUbot import *


def _is_account_owner(client, message):
    """Only the Telegram account that owns this userbot can manage sudo access."""
    sender = message.from_user
    return bool(
        (sender and sender.id == client.me.id)
        or getattr(message, "outgoing", False)
    )


async def _resolve_target(client, message):
    target_id = await extract_user(message)
    if not target_id:
        return None, "Balas pesan pengguna atau gunakan username/user ID."

    try:
        user = await client.get_users(target_id)
    except Exception as error:
        return None, f"Tidak dapat menemukan pengguna: {error}"

    if user.is_bot:
        return None, "Akun bot tidak dapat ditambahkan sebagai pengguna sudo."
    if user.id == client.me.id:
        return None, "Akun pemilik sudah memiliki akses penuh."
    return user, None


@PY.UBOT("addsudo")
async def _(client, message):
    if not _is_account_owner(client, message):
        return await message.reply("❌ Hanya pemilik userbot yang dapat menambahkan pengguna sudo.")

    msg = await message.reply("⏳ Memproses...")
    user, error = await _resolve_target(client, message)
    if error:
        return await msg.edit(error)

    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA")
    if user.id in sudo_users:
        return await msg.edit(f"ℹ️ {user.first_name} sudah memiliki akses sudo.")

    try:
        await add_to_vars(client.me.id, "SUDO_USER", user.id, "ID_NYA")
        return await msg.edit(
            f"✅ {user.mention} berhasil diberi akses sudo.\n"
            f"ID: <code>{user.id}</code>\n\n"
            "Sekarang pengguna tersebut dapat mengirim perintah dengan prefix userbot ini "
            "langsung di grup atau melalui chat pribadi. Akun userbot Anda akan memproses perintah dan mengirimkan hasilnya di tempat yang sama."
        )
    except Exception as error:
        return await msg.edit(f"❌ Gagal menyimpan akses sudo: <code>{type(error).__name__}</code>")


@PY.UBOT("delsudo")
async def _(client, message):
    if not _is_account_owner(client, message):
        return await message.reply("❌ Hanya pemilik userbot yang dapat mencabut akses sudo.")

    msg = await message.reply("⏳ Memproses...")
    user, error = await _resolve_target(client, message)
    if error:
        return await msg.edit(error)

    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA")
    if user.id not in sudo_users:
        return await msg.edit(f"ℹ️ {user.first_name} tidak memiliki akses sudo.")

    try:
        await remove_from_vars(client.me.id, "SUDO_USER", user.id, "ID_NYA")
        return await msg.edit(
            f"✅ Akses sudo {user.mention} berhasil dicabut.\n"
            "Perintah berikutnya dari pengguna tersebut tidak akan dijalankan oleh userbot ini."
        )
    except Exception as error:
        return await msg.edit(f"❌ Gagal mencabut akses sudo: <code>{type(error).__name__}</code>")


@PY.UBOT("sudolist")
async def _(client, message):
    if not _is_account_owner(client, message):
        return await message.reply("❌ Hanya pemilik userbot yang dapat melihat daftar sudo.")

    msg = await message.reply("⏳ Memuat daftar sudo...")
    sudo_users = await get_list_from_vars(client.me.id, "SUDO_USER", "ID_NYA")

    if not sudo_users:
        return await msg.edit("Belum ada pengguna sudo pada userbot ini.")

    sudo_list = []
    for user_id in sudo_users:
        try:
            user = await client.get_users(int(user_id))
            sudo_list.append(f"• {user.mention} — <code>{user.id}</code>")
        except Exception:
            sudo_list.append(f"• <code>{user_id}</code> — profil tidak dapat dimuat")

    return await msg.edit(
        "<b>Daftar pengguna sudo</b>\n\n" + "\n".join(sudo_list)
    )
