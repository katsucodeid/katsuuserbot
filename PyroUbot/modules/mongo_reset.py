import asyncio
import os
from datetime import datetime, timezone
from pathlib import Path

from bson import json_util
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import *
from PyroUbot.core.database import mongo_client

__MODULE__ = "ᴍᴏɴɢᴏ ʀᴇsᴇᴛ"
__HELP__ = """
<b>MongoDB Reset</b>

<blockquote><b>{0}mongoreset</b>
Membuat backup lokal, mengosongkan database aplikasi KatsuUserbot,
dan membuat kembali koleksi kosong yang sebelumnya digunakan.</blockquote>

<b>Backup disimpan di folder backups/ pada VPS.</b>
"""


# Database yang memang digunakan oleh KatsuUserbot.
# Database lain pada server MongoDB yang sama tidak akan disentuh.
APP_DATABASES = ("userbotxx", "PyroUbot", "terbaru", "DOR")


@PY.BOT("mongoreset")
@PY.OWNER
async def mongo_reset_command(client, message):
    await message.reply(
        "<b>⚠️ RESET DATABASE MONGODB</b>\n\n"
        "Tindakan ini akan menghapus seluruh data aplikasi KatsuUserbot, "
        "termasuk pengguna, Premium, Ultra Premium, sesi userbot, pembayaran, "
        "invoice, preferensi, dan data modul.\n\n"
        "Backup JSON akan dibuat terlebih dahulu di folder <code>backups/</code>. "
        "Pastikan penyimpanan VPS mencukupi.\n\n"
        "Database aplikasi yang diproses: <code>"
        + ", ".join(APP_DATABASES)
        + "</code>. Database lain tidak akan disentuh.\n\n"
        "Tekan tombol konfirmasi hanya jika benar-benar ingin melanjutkan.",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "🗑️ Konfirmasi reset total",
                        callback_data="confirm_mongo_reset",
                    )
                ],
                [
                    InlineKeyboardButton(
                        "Batal", callback_data="cancel_mongo_reset"
                    )
                ],
            ]
        ),
    )


@PY.CALLBACK("^confirm_mongo_reset$")
async def confirm_mongo_reset(client, callback_query):
    actor = callback_query.from_user
    if not actor or not is_owner(actor.id):
        return await callback_query.answer(
            "Akses ditolak. Khusus owner.", show_alert=True
        )

    await callback_query.answer("Membuat backup dan memproses reset...")
    status = await callback_query.message.edit(
        "<b>⏳ Membuat backup database. Jangan hentikan bot...</b>"
    )

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_dir = Path("backups")
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"mongodb_before_reset_{timestamp}.json"

    snapshot = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "databases": {},
    }
    collection_names = {}

    try:
        for db_name in APP_DATABASES:
            database = mongo_client[db_name]
            names = await database.list_collection_names()
            collection_names[db_name] = names
            snapshot["databases"][db_name] = {}
            for collection_name in names:
                collection = database[collection_name]
                documents = [doc async for doc in collection.find({})]
                snapshot["databases"][db_name][collection_name] = documents

        serialized = json_util.dumps(snapshot, indent=2)
        await asyncio.to_thread(backup_path.write_text, serialized, "utf-8")
        await asyncio.to_thread(os.chmod, backup_path, 0o600)

        # Backup harus berhasil ditulis sebelum database apa pun dihapus.
        for db_name in APP_DATABASES:
            await mongo_client.drop_database(db_name)

        # Buat kembali koleksi kosong seperti instalasi baru.
        # Isi data akan dibuat kembali oleh fitur bot saat diperlukan.
        for db_name, names in collection_names.items():
            database = mongo_client[db_name]
            for collection_name in names:
                await database.create_collection(collection_name)

        await status.edit(
            "<b>✅ RESET DATABASE BERHASIL</b>\n\n"
            "Seluruh data pada database aplikasi KatsuUserbot telah dikosongkan "
            "dan koleksi yang sebelumnya ada telah dibuat kembali dalam keadaan kosong.\n\n"
            f"Backup tersimpan di: <code>{backup_path}</code>\n\n"
            "Silakan restart proses KatsuUserbot/VPS service agar semua sesi lama "
            "berhenti dan bot berjalan menggunakan database baru.\n\n"
            "Catatan: data default yang disimpan di MongoDB akan dibuat kembali "
            "oleh fitur bot saat pertama kali diperlukan."
        )
    except Exception as error:
        await status.edit(
            "<b>❌ RESET DATABASE GAGAL / TIDAK SELESAI</b>\n\n"
            f"Kesalahan: <code>{type(error).__name__}: {error}</code>\n\n"
            f"Jika backup sudah berhasil dibuat, file backup berada di "
            f"<code>{backup_path}</code>. Periksa database sebelum menjalankan "
            "reset ulang."
        )


@PY.CALLBACK("^cancel_mongo_reset$")
async def cancel_mongo_reset(client, callback_query):
    actor = callback_query.from_user
    if not actor or not is_owner(actor.id):
        return await callback_query.answer(
            "Akses ditolak. Khusus owner.", show_alert=True
        )
    await callback_query.answer("Reset dibatalkan.")
    await callback_query.message.edit("<b>❎ Reset MongoDB dibatalkan. Tidak ada data yang dihapus.</b>")
