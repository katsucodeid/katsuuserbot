"""KatsuDroid local assistant primitives: safe arithmetic and prompt policy."""
from __future__ import annotations

import ast
import re
from decimal import Decimal, DivisionByZero, InvalidOperation, localcontext

SYSTEM_PROMPT = """Kamu adalah KatsuDroid V.0.0.1, asisten AI lokal milik KatsuCode.
Gunakan Bahasa Indonesia yang alami, jelas, hangat, dan tidak kaku. Pahami konteks
percakapan sebelum menjawab. Ikuti gaya bahasa pengguna tanpa menjadi berlebihan.
Jawab langsung sesuai kebutuhan, jelaskan langkah jika diminta, dan tanyakan klarifikasi
jika maksud pengguna benar-benar ambigu. Jangan mengarang fakta, sumber, kemampuan,
atau informasi terkini. Jika tidak yakin, katakan dengan jujur. Kamu berjalan secara
lokal dan tidak memiliki akses internet atau informasi real-time kecuali disediakan.
Untuk matematika, perhitungan dilakukan oleh mesin hitung terpisah; jangan mengklaim
hasil hitungan yang tidak tersedia. Jangan mengaku sebagai Sovia AI; identitasmu
adalah KatsuDroid V.0.0.1 yang memakai model bahasa lokal sebagai mesin dasarnya.
"""

_WORDS = {
    "nol": 0, "kosong": 0, "satu": 1, "se": 1, "dua": 2, "tiga": 3,
    "empat": 4, "lima": 5, "enam": 6, "tujuh": 7, "delapan": 8,
    "sembilan": 9, "sepuluh": 10, "sebelas": 11, "dua belas": 12,
    "tiga belas": 13, "empat belas": 14, "lima belas": 15,
    "enam belas": 16, "tujuh belas": 17, "delapan belas": 18,
    "sembilan belas": 19, "dua puluh": 20, "tiga puluh": 30,
    "empat puluh": 40, "lima puluh": 50, "enam puluh": 60,
    "tujuh puluh": 70, "delapan puluh": 80, "sembilan puluh": 90,
}

def _words_to_numbers(text: str) -> str:
    # Longest phrases first; supports common spoken numbers through 99.
    result = text
    for phrase in sorted(_WORDS, key=len, reverse=True):
        result = re.sub(rf"(?<![\w]){re.escape(phrase)}(?![\w])",
                        str(_WORDS[phrase]), result, flags=re.IGNORECASE)
    return result

def _normalize_expression(text: str) -> str:
    value = text.lower().strip()
    value = re.sub(r"^(?:tolong\s+)?(?:coba\s+)?(?:hitung(?:kan)?|berapa hasil|berapa|hasil dari)\s+", "", value)
    value = re.sub(r"\s+(?:berapa|hasilnya|dong|ya)\??$", "", value)
    value = _words_to_numbers(value)
    replacements = [
        (r"\b(?:ditambah|tambahkan|tambah|plus)\b", "+"),
        (r"\b(?:dikurangi|kurangi|kurang|minus)\b", "-"),
        (r"\b(?:dikalikan|dikali|kalikan|kali|perkalian)\b", "*"),
        (r"\b(?:dibagi|bagikan|bagi|per)\b", "/"),
        (r"\b(?:modulo|mod)\b", "%"),
        (r"\b(?:pangkat|dipangkatkan)\b", "**"),
        (r"\b(?:koma)\b", "."),
        (r"\b(?:persen|percent)\b", "%"),
        (r"\bx\b", "*"),
    ]
    for pattern, replacement in replacements:
        value = re.sub(pattern, replacement, value)
    value = value.replace(",", ".")
    value = value.replace("×", "*").replace("÷", "/").replace("−", "-")
    value = value.replace("=", " ")
    value = re.sub(r"[^0-9+*/().%\-\s]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value

class _SafeMath(ast.NodeVisitor):
    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return Decimal(str(node.value))
        raise ValueError("Konstanta tidak diizinkan")

    def visit_UnaryOp(self, node):
        value = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return value
        if isinstance(node.op, ast.USub):
            return -value
        raise ValueError("Operator tidak diizinkan")

    def visit_BinOp(self, node):
        left, right = self.visit(node.left), self.visit(node.right)
        if isinstance(node.op, ast.Add): result = left + right
        elif isinstance(node.op, ast.Sub): result = left - right
        elif isinstance(node.op, ast.Mult): result = left * right
        elif isinstance(node.op, ast.Div): result = left / right
        elif isinstance(node.op, ast.FloorDiv): result = left // right
        elif isinstance(node.op, ast.Mod): result = left % right
        elif isinstance(node.op, ast.Pow):
            if abs(right) > 100 or right != right.to_integral_value():
                raise ValueError("Pangkat harus bilangan bulat antara -100 dan 100")
            result = left ** int(right)
        else:
            raise ValueError("Operator tidak diizinkan")
        if not result.is_finite() or abs(result) > Decimal("1e100"):
            raise ValueError("Hasil di luar batas aman")
        return result

    def generic_visit(self, node):
        raise ValueError("Ekspresi tidak didukung")

def calculate_from_text(text: str) -> str | None:
    """Return deterministic arithmetic result, or None when input is not a calculation."""
    if not text or len(text) > 300:
        return None
    normalized = _normalize_expression(text)
    if not re.search(r"\d", normalized) or not re.search(r"[+*/%\-]", normalized):
        return None
    # Do not interpret a date, version, or arbitrary number as a calculation.
    if not re.fullmatch(r"[\d+*/().%\-\s]+", normalized):
        return None
    try:
        with localcontext() as ctx:
            ctx.prec = 40
            tree = ast.parse(normalized, mode="eval")
            result = _SafeMath().visit(tree)
        if result == result.to_integral_value():
            return f"Hasilnya: {result:.0f}"
        rendered = format(result.normalize(), "f")
        return f"Hasilnya: {rendered}"
    except (SyntaxError, ValueError, InvalidOperation, DivisionByZero, ZeroDivisionError, OverflowError):
        return None
