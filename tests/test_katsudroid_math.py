import ast
import re
import unittest
from decimal import Decimal, InvalidOperation
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "PyroUbot" / "modules" / "katsudroid.py"
SOURCE = MODULE_PATH.read_text(encoding="utf-8")
START = SOURCE.index("def _normalise_math")
END = SOURCE.index("\nasync def _request_llm", START)
NAMESPACE = {
    "ast": ast,
    "Decimal": Decimal,
    "InvalidOperation": InvalidOperation,
    "re": re,
    "_MATH_RE": re.compile(r"\d"),
}
exec(compile(SOURCE[START:END], str(MODULE_PATH), "exec"), NAMESPACE)
calculate_expression = NAMESPACE["calculate_expression"]


class KatsuDroidMathTests(unittest.TestCase):
    def test_basic_operations_and_precedence(self):
        self.assertEqual(calculate_expression("berapa 5 + 10 * 2?"), "25")

    def test_indonesian_operators(self):
        self.assertEqual(calculate_expression("berapa 20 dikali 3"), "60")
        self.assertEqual(calculate_expression("100 dibagi 4"), "25")
        self.assertEqual(calculate_expression("12 ditambah 8 dikurangi 5"), "15")

    def test_percent(self):
        self.assertEqual(calculate_expression("berapa 25 persen dari 240"), "60")
        self.assertEqual(calculate_expression("kalau 20 persen dari 150 berapa?"), "30")

    def test_spoken_indonesian_numbers(self):
        self.assertEqual(calculate_expression("dua tambah tiga"), "5")
        self.assertEqual(calculate_expression("dua puluh tiga dikali empat"), "92")

    def test_decimal_and_parentheses(self):
        self.assertEqual(calculate_expression("(2,5 + 1,5) * 3"), "12")

    def test_division_by_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_expression("10 / 0")

    def test_code_is_not_executed(self):
        self.assertIsNone(calculate_expression("__import__('os').system('id')"))

    def test_non_math_is_not_claimed(self):
        self.assertIsNone(calculate_expression("ceritakan tentang Indonesia"))


if __name__ == "__main__":
    unittest.main()
