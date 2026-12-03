from pathlib import Path
import sys

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput, VisitError


# Membaca grammar DSL dari folder yang sama
GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
grammar = GRAMMAR_PATH.read_text(encoding="utf-8")

# Membuat parser Lark
parser = Lark(grammar, parser="lalr")


class TypeChecker(Transformer):
    def __init__(self):
        super().__init__()
        self.symbols = {}

    # Literal angka
    def int_number(self, items):
        return "int"

    def float_number(self, items):
        return "float"

    # Mengambil tipe variabel
    def variable(self, items):
        name = str(items[0])

        if name not in self.symbols:
            raise TypeError(
                f"Variabel '{name}' belum dideklarasikan."
            )

        return self.symbols[name]

    # Memeriksa kompatibilitas tipe
    def check_type(self, expected, actual):
        if expected == "int" and actual == "float":
            raise TypeError(
                f"Ketidakcocokan tipe: diharapkan int, "
                f"tetapi ditemukan float."
            )

    # Pemeriksaan operasi numerik
    def numeric_operation(self, items, operator):
        left = items[0]
        right = items[1]

        if left not in ("int", "float") or right not in ("int", "float"):
            raise TypeError(
                f"Operasi {operator} hanya mendukung int dan float."
            )

        if left == "float" or right == "float":
            return "float"

        return "int"

    def add(self, items):
        return self.numeric_operation(items, "+")

    def sub(self, items):
        return self.numeric_operation(items, "-")

    def mul(self, items):
        return self.numeric_operation(items, "*")

    def div(self, items):
        self.numeric_operation(items, "/")
        return "float"

    # Pemeriksaan deklarasi variabel
    def declaration(self, items):
        name = str(items[0])
        declared_type = str(items[1])
        actual_type = items[2]

        if name in self.symbols:
            raise TypeError(
                f"Variabel '{name}' sudah dideklarasikan."
            )

        self.check_type(declared_type, actual_type)
        self.symbols[name] = declared_type

        print(
            f"[OK] Variabel '{name}' "
            f"dideklarasikan sebagai {declared_type}."
        )

    # Pemeriksaan return
    def return_stmt(self, items):
        expected_type = str(items[0])
        actual_type = items[1]

        self.check_type(expected_type, actual_type)

        print(
            f"[OK] Return sesuai: "
            f"{expected_type}."
        )


def run_checker(source):
    print("\n=== PEMERIKSAAN DSL ===")

    try:
        # Tahap 1: Parsing
        tree = parser.parse(source)

        print("[OK] Sintaks berhasil diparse.")

        # Tahap 2: Pemeriksaan semantik
        checker = TypeChecker()
        checker.transform(tree)

        print("\n[BERHASIL] Pemeriksaan tipe data selesai.")
        print("Symbol table:", checker.symbols)

        return True

    except UnexpectedInput as error:
        print("\n[SYNTAX ERROR] Sintaks DSL tidak valid.")
        print(error.get_context(source))
        return False

    except VisitError as error:
        print("\n[TYPE ERROR]", error.orig_exc)
        return False

    except Exception as error:
        print("\n[ERROR]", error)
        return False


def main():
    if len(sys.argv) > 1:
        source_path = Path(sys.argv[1])

        if not source_path.is_absolute():
            source_path = Path.cwd() / source_path

        if not source_path.exists():
            print(f"[ERROR] File tidak ditemukan: {source_path}")
            return 1

        source = source_path.read_text(encoding="utf-8")
    else:
        # Contoh DSL jika tidak ada file yang diberikan
        source = """
        let jumlah: int = 10
        let harga: float = 2.5
        let total: float = jumlah * harga
        return float total
        """

    return 0 if run_checker(source) else 1


if __name__ == "__main__":
    sys.exit(main())
