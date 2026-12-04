"""Pengujian otomatis grammar Lark dan pemeriksa semantik."""
import unittest

from interpreter import PARSER, analyze


class DSLTests(unittest.TestCase):
    def test_valid_int_float(self):
        source = """
        let jumlah: int = 10
        let harga: float = 2.5
        let total: float = jumlah * harga
        return float total
        """
        ok, report = analyze(source)
        self.assertTrue(ok, report)
        self.assertIn("\n=== PARSE TREE ===", report)
        self.assertIn("[PASS] Return sesuai: float", report)

    def test_int_can_widen_to_float(self):
        ok, report = analyze("let x: float = 10\nreturn float x")
        self.assertTrue(ok, report)

    def test_float_cannot_narrow_to_int(self):
        ok, report = analyze("let x: int = 2.5\nreturn int x")
        self.assertFalse(ok)
        self.assertIn("Variabel 'x' bertipe int", report)

    def test_mixed_expression_is_float(self):
        ok, report = analyze(
            "let a: int = 2\nlet b: float = 1.5\n"
            "let c: float = a + b\nreturn float c"
        )
        self.assertTrue(ok, report)

    def test_division_returns_float(self):
        ok, report = analyze(
            "let a: int = 10\nlet b: int = 2\n"
            "let c: float = a / b\nreturn float c"
        )
        self.assertTrue(ok, report)

    def test_undefined_variable(self):
        ok, report = analyze("let x: int = missing + 1\nreturn int x")
        self.assertFalse(ok)
        self.assertIn("belum dideklarasikan", report)

    def test_duplicate_declaration(self):
        ok, report = analyze(
            "let x: int = 1\nlet x: int = 2\nreturn int x"
        )
        self.assertFalse(ok)
        self.assertIn("sudah dideklarasikan", report)

    def test_return_type_mismatch(self):
        ok, report = analyze("let x: float = 2.5\nreturn int x")
        self.assertFalse(ok)
        self.assertIn("Return mengharapkan int", report)

    def test_missing_colon_is_syntax_error(self):
        ok, report = analyze("let jumlah int = 10\nreturn int 10")
        self.assertFalse(ok)
        self.assertIn("[SYNTAX ERROR]", report)

    def test_missing_return(self):
        ok, report = analyze("let x: int = 1")
        self.assertFalse(ok)
        self.assertIn("harus memiliki satu pernyataan return", report)

    def test_operator_precedence_and_parentheses(self):
        tree = PARSER.parse(
            "let x: int = 2 + 3 * 4\nreturn int (x)"
        )
        self.assertEqual(tree.data, "start")
        ok, report = analyze("let x: int = 2 + 3 * 4\nreturn int (x)")
        self.assertTrue(ok, report)

    def test_unary_minus_and_comments(self):
        ok, report = analyze(
            "# komentar DSL\nlet x: int = -10\n"
            "let y: float = -2.5\nreturn float y"
        )
        self.assertTrue(ok, report)


if __name__ == "__main__":
    unittest.main(verbosity=2)
