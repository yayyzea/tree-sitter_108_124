from __future__ import annotations

import argparse
from pathlib import Path
from pyexpat.errors import messages
import sys

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedInput

HERE = Path(__file__).resolve().parent
GRAMMAR_PATH = HERE / "grammar.lark"
PARSER = Lark(
    GRAMMAR_PATH.read_text(encoding="utf-8"),
    parser="lalr"
)

class SemanticError(Exception):
    """Kesalahan semantik pada program DSL."""

class TypeChecker:
    """Menafsirkan parse tree dan memeriksa tipe dengan symbol table."""

    def __init__(self) -> None:
        self.symbols: dict[str, str] = {}
        self.messages: list[str] = []
        self.return_seen = False

    @staticmethod
    def compatible(expected: str, actual: str) -> bool:
        # Pelebaran int -> float diperbolehkan; float -> int tidak.
        return expected == actual or (
            expected == "float" and actual == "int"
        )

    def infer(self, node: Tree | Token) -> str:
        if isinstance(node, Token):
            raise SemanticError(
                f"Token tidak dapat dievaluasi sebagai ekspresi: {node}"
            )

        kind = str(node.data)

        if kind == "int_number":
            return "int"

        if kind == "float_number":
            return "float"

        if kind == "variable":
            name = str(node.children[0])

            if name not in self.symbols:
                raise SemanticError(
                    f"Variabel '{name}' belum dideklarasikan."
                )

            return self.symbols[name]

        if kind == "neg":
            return self.infer(node.children[0])

        if kind in {"add", "sub", "mul", "div"}:
            left_type = self.infer(node.children[0])
            right_type = self.infer(node.children[1])

            if kind == "div":
                return "float"

            return (
                "float"
                if "float" in (left_type, right_type)
                else "int"
            )

        raise SemanticError(
            f"Jenis ekspresi tidak dikenal: {kind}"
        )

    def execute(self, tree: Tree) -> list[str]:
        if tree.data != "start":
            raise SemanticError(
                "Root parse tree tidak sesuai dengan program."
            )

        for statement in tree.children:
            if self.return_seen:
                raise SemanticError(
                    "Pernyataan tidak boleh muncul setelah return."
                )

            if not isinstance(statement, Tree):
                continue

            if statement.data == "declaration":
                name = str(statement.children[0])
                declared_type = str(statement.children[1])
                actual_type = self.infer(statement.children[2])

                if name in self.symbols:
                    raise SemanticError(
                        f"Variabel '{name}' sudah dideklarasikan."
                    )

                if not self.compatible(declared_type, actual_type):
                    raise SemanticError(
                        f"Variabel '{name}' bertipe {declared_type}, "
                        f"tetapi ekspresinya bertipe {actual_type}."
                    )

                self.symbols[name] = declared_type

                self.messages.append(
                    f"[PASS] Variabel '{name}' dideklarasikan "
                    f"sebagai {declared_type} "
                    f"(ekspresi: {actual_type})."
                )

            elif statement.data == "return_stmt":
                expected_type = str(statement.children[0])
                actual_type = self.infer(statement.children[1])

                if not self.compatible(expected_type, actual_type):
                    raise SemanticError(
                        f"Return mengharapkan {expected_type}, "
                        f"tetapi ekspresi bertipe {actual_type}."
                    )

                self.messages.append(
                    f"[PASS] Return sesuai: {expected_type} "
                    f"(ekspresi: {actual_type})."
                )

                self.return_seen = True

            else:
                raise SemanticError(
                    f"Statement tidak dikenal: {statement.data}"
                )

        if not self.return_seen:
            raise SemanticError(
                "Program harus memiliki satu pernyataan return."
            )

        return self.messages

def run_checker(source):
    print("\n=== PEMERIKSAAN DSL ===")

    try:
        # Tahap 1: Parsing
        tree = PARSER.parse(source)

        print("[OK] Sintaks berhasil diparse.")

        # Menampilkan parse tree
        print("\n=== PARSE TREE ===")
        print(tree.pretty())

        # Tahap 2: Pemeriksaan semantik
        checker = TypeChecker()
        messages = checker.execute(tree)

        for message in messages:
            print(message)

        print("\n[BERHASIL] Pemeriksaan tipe data selesai.")
        print("Symbol table:", checker.symbols)

        return True

    except UnexpectedInput as error:
        print("\n[SYNTAX ERROR] Sintaks DSL tidak valid.")
        print(error.get_context(source))
        return False

    except SemanticError as error:
        print("\n[SEMANTIC ERROR]", error)
        return False

    except Exception as error:
        print("\n[ERROR]", error)
        return False

def analyze(source: str, show_tree: bool = True) -> tuple[bool, str]:
    output = []

    try:
        tree = PARSER.parse(source)
        output.append("[OK] Sintaks berhasil diparse.")

        if show_tree:
            output.append("\n=== PARSE TREE ===")
            output.append(tree.pretty())

        checker = TypeChecker()
        messages = checker.execute(tree)

        output.extend(messages)
        output.append("\n[BERHASIL] Pemeriksaan tipe data selesai.")
        output.append(f"Symbol table: {checker.symbols}")

        return True, "\n".join(output)

    except UnexpectedInput as error:
        output.append("\n[SYNTAX ERROR] Sintaks DSL tidak valid.")
        output.append(error.get_context(source))
        return False, "\n".join(output)

    except SemanticError as error:
        output.append(f"\n[SEMANTIC ERROR] {error}")
        return False, "\n".join(output)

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
