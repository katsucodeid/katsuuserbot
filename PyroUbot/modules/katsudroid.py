"""KatsuDroid V.0.0.1 — local Indonesian chat powered by llama.cpp."""
import ast
import asyncio
import html
import os
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

import aiohttp

from PyroUbot import PY

__MODULE__ = "KATSUDROID"
__HELP__ = """
<blockquote><b>KatsuDroid V.0.0.1 — AI lokal</b>

<code>{0}kd [pertanyaan]</code> — ngobrol dengan AI lokal
<code>{0}katsudroid status</code> — cek koneksi mesin AI
<code>{0}katsudroid reset</code> — hapus konteks percakapan

KatsuDroid berjalan menggunakan model lokal di VPS. Model harus dipasang
dan dikonfigurasi terlebih dahulu. Perhitungan dasar diproses dengan
mesin matematika terpisah.
</blockquote>
"""

VERSION = "0.0.1"
BASE_URL = os.getenv("KATSU_LLM_URL", "http://127.0.0.1:8081").rstrip("/")
MODEL_NAME = os.getenv("KATSU_LLM_MODEL", "local")
MODEL_PATH = os.getenv("KATSU_MODEL_PATH", "").strip()
MAX_TOKENS = max(64, min(int(os.getenv("KATSU_MAX_TOKENS", "384")), 1024))
TEMPERATURE = max(0.0, min(float(os.getenv("KATSU_TEMPERATURE", "0.7")), 1.5))
HISTORY_TURNS = max(1, min(int(os.getenv("KATSU_HISTORY_TURNS", "4")), 8))
REQUEST_TIMEOUT = max(30, min(int(os.getenv("KATSU_TIMEOUT", "180")), 600))

_SYSTEM_PROMPT = (
    "Namamu KatsuDroid, asisten AI lokal buatan KatsuCode. "
    "Jawab terutama dalam bahasa Indonesia yang alami, luwes, ramah, "
    "jelas, dan tidak kaku. Pahami bahasa percakapan sehari-hari, "
    "singkatan umum, typo ringan, serta maksud dari konteks sebelumnya. "
    "Jangan mengarang fakta. Jika tidak yakin atau informasi tidak cukup, "
    "katakan dengan jujur lalu jelaskan apa yang perlu diperjelas. "
    "Berikan jawaban langsung dan relevan; gunakan langkah atau contoh "
    "ketika membantu. Jangan mengaku memiliki akses internet, file, "
    "atau ingatan di luar riwayat percakapan yang diberikan. "
    "Untuk pertanyaan matematika, hitung dengan teliti dan jelaskan "
    "langkah bila diminta. Jangan mengklaim selalu benar."
)

_HISTORY = {}
_HISTORY_LOCK = asyncio.Lock()
_REQUEST_SEMAPHORE = asyncio.Semaphore(1)
_MATH_RE = re.compile(r"\d")


def _normalise_math(text):
    value = _words_to_numbers(text.lower().strip())
    value = re.sub(r"\b(berapa hasil|berapa|hitung|kalkulasikan|tolong hitung|tolong|coba|kalau|jika|hasil dari|adalah)\b", " ", value)
    value = re.sub(r"\b(?:berapa|hasilnya|dong|ya)\??$", " ", value)
    value = re.sub(r"\bakar kuadrat dari\s*(\d+(?:[.,]\d+)?)", r"sqrt(\1)", value)
    value = re.sub(r"\b(\d+(?:[.,]\d+)?)\s*(?:persen|percent)\s+dari\s+(\d+(?:[.,]\d+)?)\b", r"(\1/100)*\2", value)
    value = re.sub(r"(\d+(?:[.,]\d+)?)\s*%\s*dari\s*(\d+(?:[.,]\d+)?)", r"(\1/100)*\2", value)
    replacements = (
        (r"\bdikali\b|\bkali\b", "*"),
        (r"\bdibagi\b|\bbagi\b|\bper\b", "/"),
        (r"\bditambah\b|\btambah\b|\bplus\b", "+"),
        (r"\bdikurangi\b|\bkurangi\b|\bkurang\b|\bminus\b", "-"),
        (r"\bdipangkatkan\b|\bpangkat\b", "**"),
        (r"\bmodulo\b|\bmod\b", "%"),
    )
    for pattern, replacement in replacements:
        value = re.sub(pattern, replacement, value)
    value = re.sub(r"(?<=\d)\s*x\s*(?=\d)", "*", value)
    value = value.replace(",", ".").replace("^", "**")
    value = re.sub(r"[?=]", " ", value)
    return value.strip()


def _safe_decimal_node(node):
    if isinstance(node, ast.Expression):
        return _safe_decimal_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return Decimal(str(node.value))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        number = _safe_decimal_node(node.operand)
        return number if isinstance(node.op, ast.UAdd) else -number
    if isinstance(node, ast.BinOp):
        left = _safe_decimal_node(node.left)
        right = _safe_decimal_node(node.right)
        if isinstance(node.op, ast.Add):
            result = left + right
        elif isinstance(node.op, ast.Sub):
            result = left - right
        elif isinstance(node.op, ast.Mult):
            result = left * right
        elif isinstance(node.op, ast.Div):
            result = left / right
        elif isinstance(node.op, ast.FloorDiv):
            result = left // right
        elif isinstance(node.op, ast.Mod):
            result = left % right
        elif isinstance(node.op, ast.Pow):
            if right != right.to_integral_value() or abs(right) > 100:
                raise ValueError("Pangkat harus berupa bilangan bulat antara -100 dan 100.")
            result = left ** int(right)
        else:
            raise ValueError("Operator tidak didukung.")
        if not result.is_finite() or abs(result) > Decimal("1e100"):
            raise ValueError("Hasil terlalu besar untuk dihitung.")
        return result
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt" and len(node.args) == 1 and not node.keywords:
        number = _safe_decimal_node(node.args[0])
        if number < 0:
            raise ValueError("Akar kuadrat bilangan negatif tidak didukung.")
        return number.sqrt()
    raise ValueError("Ekspresi hanya boleh berisi angka dan operasi matematika dasar.")


def calculate_expression(text):
    """Return a safe calculation result, or None when text is not a math query."""
    if not text or len(text) > 300:
        return None
    normalized = _normalise_math(text)
    if not _MATH_RE.search(normalized):
        return None
    numeric_only = normalized.replace("sqrt", "")
    if not normalized or re.search(r"[a-z]", numeric_only):
        return None
    if not re.fullmatch(r"[0-9\s.+\-*/()%]*", numeric_only):
        return None
    try:
        tree = ast.parse(normalized, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 64:
            raise ValueError("Ekspresi terlalu panjang.")
        result = _safe_decimal_node(tree)
        if not result.is_finite():
            raise ValueError("Hasil tidak valid.")
        if result == result.to_integral_value():
            return f"{result:.0f}"
        return format(result.normalize(), "f")
    except (SyntaxError, InvalidOperation, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Ekspresi matematika tidak valid atau terjadi pembagian dengan nol.") from error


_WORDS = {
    "nol": 0, "kosong": 0, "satu": 1, "se": 1, "dua": 2, "tiga": 3,
    "empat": 4, "lima": 5, "enam": 6, "tujuh": 7, "delapan": 8,
    "sembilan": 9, "sepuluh": 10, "sebelas": 11, "dua belas": 12,
    "tiga belas": 13, "empat belas": 14, "lima belas": 15,
    "enam belas": 16, "tujuh belas": 17, "delapan belas": 18,
    "sembilan belas": 19, "seratus": 100, "seribu": 1000,
}
_TENS = {
    "dua puluh": 20, "tiga puluh": 30, "empat puluh": 40,
    "lima puluh": 50, "enam puluh": 60, "tujuh puluh": 70,
    "delapan puluh": 80, "sembilan puluh": 90,
}


def _words_to_numbers(text):
    result = text
    for phrase, tens in sorted(_TENS.items(), key=lambda item: len(item[0]), reverse=True):
        result = re.sub(
            rf"(?<![\w]){re.escape(phrase)}\s+(satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan)(?![\w])",
            lambda match: str(tens + _WORDS[match.group(1)]),
            result,
        )
    for phrase in sorted(_TENS, key=len, reverse=True):
        result = re.sub(
            rf"(?<![\w]){re.escape(phrase)}(?![\w])",
            str(_TENS[phrase]),
            result,
        )
    for phrase in sorted(_WORDS, key=len, reverse=True):
        result = re.sub(
            rf"(?<![\w]){re.escape(phrase)}(?![\w])",
            str(_WORDS[phrase]),
            result,
        )
    return result


def _history_key(client, message):
    sender = message.from_user.id if message.from_user else client.me.id
    return (int(client.me.id), int(message.chat.id), int(sender))


async def _request_llm(messages):
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT, connect=8, sock_read=REQUEST_TIMEOUT)
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "stream": False,
    }
    async with _REQUEST_SEMAPHORE:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{BASE_URL}/v1/chat/completions", json=payload) as response:
                if response.status != 200:
                    detail = (await response.text())[:300]
                    raise RuntimeError(f"Mesin AI mengembalikan HTTP {response.status}: {detail}")
                data = await response.json()
        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError("Mesin AI tidak mengirim jawaban.")
        answer = choices[0].get("message", {}).get("content", "")
        if isinstance(answer, list):
            answer = "".join(part.get("text", "") for part in answer if isinstance(part, dict))
        answer = str(answer).strip()
        if not answer:
            raise RuntimeError("Jawaban AI kosong.")
        return answer[:12000]


async def _show_status(message):
    if not MODEL_PATH or not Path(MODEL_PATH).is_file():
        return await message.reply_text(
            "⚙️ <b>KatsuDroid V.0.0.1 belum dikonfigurasi.</b>\n\n"
            "Atur <code>KATSU_MODEL_PATH</code> ke lokasi file model GGUF, "
            "jalankan <code>llama-server</code> di 127.0.0.1:8081, lalu restart userbot."
        )
    timeout = aiohttp.ClientTimeout(total=5, connect=3)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(f"{BASE_URL}/health") as response:
                healthy = response.status == 200
        if healthy:
            return await message.reply_text(
                "🟢 <b>KatsuDroid V.0.0.1 siap.</b>\n"
                f"Endpoint: <code>{html.escape(BASE_URL)}</code>\n"
                f"Model: <code>{html.escape(Path(MODEL_PATH).name)}</code>"
            )
    except Exception:
        pass
    await message.reply_text(
        "🟠 <b>Model sudah dikonfigurasi, tetapi mesin AI belum merespons.</b>\n"
        "Pastikan proses <code>llama-server</code> aktif dan port lokalnya benar."
    )


@PY.UBOT("katsudroid|kd")
@PY.TOP_CMD
async def katsudroid_handler(client, message):
    raw = message.text or ""
    parts = raw.split(maxsplit=1)
    query = parts[1].strip() if len(parts) > 1 else ""

    if query.lower() == "status":
        return await _show_status(message)
    if query.lower() in {"reset", "hapus", "lupakan"}:
        async with _HISTORY_LOCK:
            _HISTORY.pop(_history_key(client, message), None)
        return await message.reply_text("🧹 Konteks percakapan KatsuDroid untuk chat ini sudah dibersihkan.")

    if not query:
        return await message.reply_text(
            "Halo! Aku <b>KatsuDroid V.0.0.1</b>.\n"
            "Tanyakan sesuatu dengan bahasa sehari-hari, misalnya:\n"
            "<code>.kd jelaskan kenapa langit berwarna biru</code>\n"
            "<code>.kd kalau 25 persen dari 240 berapa?</code>\n\n"
            "Gunakan <code>.kd reset</code> untuk menghapus konteks."
        )

    try:
        calculation = calculate_expression(query)
    except ValueError as error:
        return await message.reply_text(f"🧮 {html.escape(str(error))}")

    if calculation is not None:
        return await message.reply_text(f"🧮 <b>Hasil:</b> <code>{html.escape(calculation)}</code>")

    if not MODEL_PATH or not Path(MODEL_PATH).is_file():
        return await message.reply_text(
            "⚙️ <b>Mesin KatsuDroid belum dipasang.</b>\n"
            "Modul Telegram sudah tersedia, tetapi model lokal belum dikonfigurasi. "
            "Ikuti <code>docs/KATSUDROID.md</code> untuk memasang mesin dan model GGUF."
        )

    status = await message.reply_text("🧠 KatsuDroid sedang memahami pertanyaanmu…")
    key = _history_key(client, message)
    async with _HISTORY_LOCK:
        history = list(_HISTORY.get(key, []))
    messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": query[:4000]})

    try:
        answer = await _request_llm(messages)
        async with _HISTORY_LOCK:
            updated = history + [
                {"role": "user", "content": query[:4000]},
                {"role": "assistant", "content": answer},
            ]
            _HISTORY[key] = updated[-(HISTORY_TURNS * 2):]
        await status.edit_text(html.escape(answer[:3900]))
    except asyncio.TimeoutError:
        await status.edit_text("⏳ Model membutuhkan waktu terlalu lama. Coba pertanyaan lebih singkat atau gunakan model yang lebih ringan.")
    except aiohttp.ClientError:
        await status.edit_text(
            "🔌 KatsuDroid tidak dapat terhubung ke mesin AI lokal.\n"
            "Pastikan <code>llama-server</code> aktif di VPS."
        )
    except Exception as error:
        await status.edit_text(f"⚠️ KatsuDroid gagal menjawab: <code>{html.escape(str(error)[:500])}</code>")
