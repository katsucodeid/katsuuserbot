"""KatsuDroid V.0.0.1 — local-only conversational assistant for Katsu Userbot."""
import asyncio
import html
import os
from collections import deque

import aiohttp
from pyrogram import enums

from PyroUbot import *
from PyroUbot.core.katsudroid import SYSTEM_PROMPT, calculate_from_text

__MODULE__ = "KatsuDroid"
__HELP__ = """
<b>KATSU DROID V.0.0.1</b>
Asisten percakapan lokal dengan model GGUF di VPS. Tidak memakai API AI cloud.

<b>Perintah:</b>
• <code>.kd pertanyaan kamu</code> — ngobrol dengan KatsuDroid
• <code>.katsudroid pertanyaan kamu</code> — nama lengkap
• <code>.kd reset</code> — hapus konteks percakapanmu
• <code>.kd status</code> — cek koneksi mesin AI lokal
• <code>.kd 125 dikali 8</code> — hitung langsung secara presisi

<b>Catatan:</b> Model harus dipasang dan dijalankan di VPS terlebih dahulu.
"""

API_URL = os.getenv("KATSU_DROID_URL", "http://127.0.0.1:8080/v1/chat/completions")
MODEL_NAME = os.getenv("KATSU_DROID_MODEL", "soviaai212/SOVIA-AI-3B:Q4_K_M")
MAX_TOKENS = max(64, min(int(os.getenv("KATSU_DROID_MAX_TOKENS", "384")), 1024))
TEMPERATURE = max(0.0, min(float(os.getenv("KATSU_DROID_TEMPERATURE", "0.65")), 1.2))
HISTORY_TURNS = max(2, min(int(os.getenv("KATSU_DROID_HISTORY", "6")), 12))
TIMEOUT_SECONDS = max(30, min(int(os.getenv("KATSU_DROID_TIMEOUT", "180")), 600))

_HISTORY = {}
_LOCKS = {}
_MAX_HISTORY_CHARS = 9000
_SEMAPHORE = asyncio.Semaphore(1)

def _key(message):
    sender = message.from_user.id if message.from_user else 0
    return (message.chat.id, sender)

def _history(key):
    return _HISTORY.setdefault(key, deque(maxlen=HISTORY_TURNS * 2))

def _trim_history(history):
    while sum(len(item.get("content", "")) for item in history) > _MAX_HISTORY_CHARS and len(history) > 2:
        history.popleft()

async def _request(messages):
    timeout = aiohttp.ClientTimeout(total=TIMEOUT_SECONDS, connect=5)
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "stream": False,
    }
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(API_URL, json=payload) as response:
            if response.status != 200:
                body = (await response.text())[:500]
                raise RuntimeError(f"HTTP {response.status}: {body}")
            data = await response.json()
    return data["choices"][0]["message"]["content"].strip()

@PY.UBOT("katsudroid|kd")
@PY.TOP_CMD
async def katsudroid_handler(client, message):
    raw = message.text or ""
    query = raw.split(None, 1)[1].strip() if len(raw.split(None, 1)) > 1 else ""
    key = _key(message)

    if query.lower() in {"reset", "hapus", "lupakan"}:
        _HISTORY.pop(key, None)
        return await message.reply_text("🧹 Konteks percakapan KatsuDroid untuk chat ini sudah dibersihkan.")

    if query.lower() in {"status", "cek"}:
        try:
            timeout = aiohttp.ClientTimeout(total=8)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(API_URL.rsplit("/v1/", 1)[0] + "/health") as response:
                    healthy = response.status == 200
            state = "🟢 aktif dan siap menerima pesan" if healthy else "🟠 server merespons, tetapi model belum siap"
        except Exception:
            state = "🔴 tidak terhubung. Pastikan llama.cpp berjalan di VPS."
        return await message.reply_text(
            "<b>KatsuDroid V.0.0.1</b>\n"
            f"Mesin lokal: {html.escape(state)}\n"
            f"Endpoint: <code>{html.escape(API_URL)}</code>",
            parse_mode=enums.ParseMode.HTML,
        )

    if not query and message.reply_to_message:
        query = message.reply_to_message.text or message.reply_to_message.caption or ""
    if not query:
        return await message.reply_text(
            "Tulis pertanyaan setelah perintah. Contoh: <code>.kd jelaskan kenapa langit berwarna biru</code>\n"
            "Gunakan <code>.kd reset</code> untuk menghapus konteks.",
            parse_mode=enums.ParseMode.HTML,
        )

    # Exact arithmetic is handled locally and never delegated to the language model.
    math_answer = calculate_from_text(query)
    if math_answer:
        return await message.reply_text(f"🧮 {html.escape(math_answer)}", parse_mode=enums.ParseMode.HTML)

    lock = _LOCKS.setdefault(key, asyncio.Lock())
    async with lock:
        status = await message.reply_text("🤖 <b>KatsuDroid sedang memahami pesanmu...</b>", parse_mode=enums.ParseMode.HTML)
        history = _history(key)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(list(history))
        messages.append({"role": "user", "content": query[:4000]})

        try:
            async with _SEMAPHORE:
                answer = await _request(messages)
            if not answer:
                raise RuntimeError("Model mengembalikan jawaban kosong.")
            answer = answer[:3900]
            history.append({"role": "user", "content": query[:4000]})
            history.append({"role": "assistant", "content": answer})
            _trim_history(history)
            await status.edit_text(
                f"<b>KatsuDroid V.0.0.1</b>\n\n{html.escape(answer)}",
                parse_mode=enums.ParseMode.HTML,
                disable_web_page_preview=True,
            )
        except asyncio.TimeoutError:
            await status.edit_text(
                "⏳ Proses AI melewati batas waktu. Model di VPS mungkin sedang memuat atau CPU terlalu sibuk. Coba lagi dengan pertanyaan lebih singkat."
            )
        except (aiohttp.ClientError, KeyError, ValueError, RuntimeError) as error:
            print(f"[KatsuDroid] {type(error).__name__}: {error}")
            await status.edit_text(
                "⚠️ KatsuDroid belum dapat menjawab karena mesin AI lokal tidak siap.\n"
                "Pastikan model sudah diunduh dan server llama.cpp aktif.\n"
                "Cek dengan <code>.kd status</code>.",
                parse_mode=enums.ParseMode.HTML,
            )
