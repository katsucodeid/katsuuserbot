import unittest

from PyroUbot.core.katsudroid import calculate_from_text


class KatsuDroidMathTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(calculate_from_text("hitung 12 tambah 3"), "Hasilnya: 15")
        self.assertEqual(calculate_from_text("125 dikali 8"), "Hasilnya: 1000")
        self.assertEqual(calculate_from_text("100 dibagi 4"), "Hasilnya: 25")

    def test_spoken_indonesian_numbers(self):
        self.assertEqual(calculate_from_text("dua ditambah tiga"), "Hasilnya: 5")
        self.assertEqual(calculate_from_text("dua puluh tiga dikali empat"), "Hasilnya: 92")

    def test_parentheses_power_and_percentage(self):
        self.assertEqual(calculate_from_text("(10 + 5) * 2"), "Hasilnya: 30")
        self.assertEqual(calculate_from_text("3 pangkat 2"), "Hasilnya: 9")
        self.assertEqual(calculate_from_text("20 persen dari 150"), "Hasilnya: 30")

    def test_decimal_and_division_by_zero(self):
        self.assertEqual(calculate_from_text("1 dibagi 4"), "Hasilnya: 0.25")
        self.assertIsNone(calculate_from_text("1 dibagi 0"))

    def test_non_math_and_unsafe_input(self):
        self.assertIsNone(calculate_from_text("halo, apa kabar?"))
        self.assertIsNone(calculate_from_text("__import__('os').system('id')"))


if __name__ == "__main__":
    unittest.main()
