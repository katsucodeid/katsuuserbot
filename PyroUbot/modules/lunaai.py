from PyroUbot import *
from pyrogram.enums import ChatAction
import google.generativeai as genai
import time

# Konfigurasi API Key Gemini
# Ganti string di bawah dengan API Key asli Anda jika contoh ini kedaluwarsa
genai.configure(api_key="AQ.Ab8RN6JhWKPdURXOH8ygtMYb2Orq2-F0iy0CTe4m4oPokdljvA")

# Menggunakan model Gemini 1.5 Pro
model = genai.GenerativeModel('gemini-1.5-pro')

__MODULE__ = "Luna AI"
__HELP__ = """
<blockquote><b>Bantuan Untuk Luna AI

perintah : <code>{0}luna</code>
    Membantu dalam Pemrograman, Menjelaskan kode, debugging, Perencanaan, atau proyek menggunakan kecerdasan Gemini Pro.</b></blockquote>
"""

@PY.UBOT("luna")
@PY.TOP_CMD
async def chat_gemini(client, message):
    try:
        # Menampilkan status 'Typing...' di obrolan
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)

        # Mengecek apakah ada teks setelah perintah .luna
        if len(message.command) < 2:
            await message.reply_text(
                "<emoji id=5019523782004441717>❌</emoji> Mohon gunakan format\ncontoh : `.luna apakah bumi bulat`"
            )
        else:
            # Mengirim pesan sementara
            prs = await message.reply_text("<emoji id=5319230516929502602>🔍</emoji> Luna sedang berpikir...")
            
            # Mengambil pertanyaan (teks setelah spasi pertama)
            pertanyaan = message.text.split(' ', 1)[1]

            # Mencatat waktu sebelum mengirim request ke API
            start_time = time.time()

            try:
                # Mengirim pertanyaan ke Gemini Pro
                response = model.generate_content(pertanyaan)
                jawaban = response.text
                
                # Mencatat waktu setelah mendapat balasan
                end_time = time.time()
                
                # Menghitung jeda (waktu proses) dalam hitungan detik (dibulatkan 2 angka di belakang koma)
                jeda_waktu = round(end_time - start_time, 2)

                # Mengedit pesan sementara dengan hasil akhir dan jeda waktu
                await prs.edit(
                    f"<blockquote>{jawaban}</blockquote>\n\n⏱ <b>Waktu proses:</b> {jeda_waktu} detik"
                )
                
            except Exception as api_error:
                # Menangkap error khusus dari sisi Google/Gemini
                await prs.edit(f"<emoji id=5019523782004441717>❌</emoji> API Error: `{api_error}`")

    except Exception as e:
        # Menangkap error umum dari bot/Pyrogram
        await message.reply_text(f"Terjadi kesalahan sistem: `{e}`")
