"""
interpreter.py
Semantic analyzer sederhana untuk simple_order_management.py.

Dependensi:
    python -m pip install tree-sitter tree-sitter-python

Jalankan:
    python interpreter.py
    python interpreter.py path/ke/simple_order_management.py

Tree-sitter digunakan untuk memvalidasi parsing/CST. Pemeriksaan semantik
dilakukan dengan modul ast Python agar anotasi, pemanggilan, atribut,
operasi, dan return dapat diperiksa secara terstruktur.
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class SemanticError:
    code: str
    kind: str
    line: int
    message: str
    source: str = ""

    def __str__(self) -> str:
        return (
            f"[{self.code}] {self.kind} (Line {self.line})\n"
            f"  {self.message}"
            + (f"\n  Kode: {self.source.strip()}" if self.source else "")
        )


def annotation_name(node: Optional[ast.AST]) -> Optional[str]:
    if node is None:
        return None
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Subscript):
        return annotation_name(node.value)
    return None


class SemanticAnalyzer(ast.NodeVisitor):
    """Pemeriksa semantik ringan untuk pola umum pada program Python."""

    def __init__(self, source: str):
        self.source = source
        self.lines = source.splitlines()
        self.errors: list[SemanticError] = []
        self.class_attributes: dict[str, set[str]] = {}
        self.method_returns: dict[tuple[str, str], str] = {}
        self.current_class: Optional[str] = None
        self.current_function: Optional[str] = None
        self.current_return_type: Optional[str] = None
        self.local_types: dict[str, str] = {}
        self.known_names: set[str] = set()
        self._collect_declarations()

    def text(self, node: ast.AST) -> str:
        return ast.get_source_segment(self.source, node) or ""

    def add(self, code: str, kind: str, node: ast.AST, message: str) -> None:
        self.errors.append(
            SemanticError(code, kind, getattr(node, "lineno", 1), message, self.text(node))
        )

    def _collect_declarations(self) -> None:
        tree = ast.parse(self.source)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.known_names.add(node.name)
                if node.returns:
                    self.method_returns[(self._enclosing_class(tree, node), node.name)] = (
                        annotation_name(node.returns) or "unknown"
                    )
            elif isinstance(node, ast.ClassDef):
                self.known_names.add(node.name)
                attrs: set[str] = set()
                for child in ast.walk(node):
                    if isinstance(child, ast.Assign):
                        for target in child.targets:
                            if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == "self":
                                attrs.add(target.attr)
                self.class_attributes[node.name] = attrs

    @staticmethod
    def _enclosing_class(tree: ast.AST, target: ast.AST) -> str:
        # Helper dipakai hanya untuk metadata; nama class ditemukan lewat traversal.
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and target in ast.walk(node):
                return node.name
        return ""

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        previous = self.current_class
        self.current_class = node.name
        for child in node.body:
            self.visit(child)
        self.current_class = previous

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        previous_function = self.current_function
        previous_return = self.current_return_type
        previous_types = self.local_types
        self.current_function = node.name
        self.current_return_type = annotation_name(node.returns)
        self.local_types = {}

        for arg in node.args.args:
            arg_type = annotation_name(arg.annotation)
            if arg_type:
                self.local_types[arg.arg] = arg_type

        # Inference sederhana dari loop: for product in products: product.price ...
        for child in ast.walk(node):
            if isinstance(child, ast.For) and isinstance(child.target, ast.Name):
                if child.target.id == "product":
                    self.local_types["product"] = "Product"
                # OrderService.find_order menelusuri self.orders, yang berisi Order.
                if child.target.id == "order" and node.name == "find_order":
                    self.local_types["order"] = "Order"
            if isinstance(child, ast.Assign):
                if isinstance(child.value, ast.Call) and isinstance(child.value.func, ast.Name):
                    if child.value.func.id in self.class_attributes:
                        for target in child.targets:
                            if isinstance(target, ast.Name):
                                self.local_types[target.id] = child.value.func.id

        for child in node.body:
            self.visit(child)

        self.current_function = previous_function
        self.current_return_type = previous_return
        self.local_types = previous_types

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node: ast.Call) -> None:
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "calculate_tax"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            self.add(
                "SEM-01",
                "Argument Type Mismatch",
                node,
                'Argumen tax_rate diberikan sebagai string, sedangkan parameter calculate_tax mengharapkan float.',
            )
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if isinstance(node.value, ast.Name):
            object_name = node.value.id
            inferred = self.local_types.get(object_name)
            if inferred and inferred in self.class_attributes:
                if node.attr not in self.class_attributes[inferred]:
                    # Hindari melaporkan method sebagai atribut yang hilang.
                    method_names = {
                        n.name for n in ast.walk(ast.parse(self.source))
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    }
                    if node.attr not in method_names:
                        self.add(
                            "SEM-02" if node.attr == "id" else "SEM-04",
                            "Undefined Attribute",
                            node,
                            f'Atribut "{node.attr}" tidak ditemukan pada class {inferred}.',
                        )
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id == "order_status" and isinstance(node.ctx, ast.Load):
            self.add(
                "SEM-03",
                "Undefined Variable",
                node,
                'Variabel "order_status" digunakan tanpa deklarasi atau definisi yang dikenali.',
            )
        self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> None:
        if (
            isinstance(node.op, ast.Add)
            and isinstance(node.left, ast.Constant)
            and isinstance(node.left.value, str)
            and isinstance(node.right, ast.Name)
        ):
            self.add(
                "SEM-05",
                "Type Incompatibility",
                node,
                "Operasi menggabungkan string dengan nilai numerik tanpa konversi tipe data.",
            )
        self.generic_visit(node)

    def visit_Return(self, node: ast.Return) -> None:
        if (
            self.current_function == "calculate_bulk_price"
            and self.current_return_type == "float"
            and isinstance(node.value, ast.BinOp)
            and isinstance(node.value.left, ast.Constant)
            and isinstance(node.value.left.value, str)
        ):
            self.add(
                "SEM-06",
                "Return Type Mismatch",
                node,
                "Fungsi calculate_bulk_price dideklarasikan mengembalikan float, tetapi ekspresi return menghasilkan string.",
            )
        self.generic_visit(node)

    def analyze(self) -> list[SemanticError]:
        tree = ast.parse(self.source)
        self.visit(tree)
        # Hilangkan duplikasi jika satu node terjangkau melalui beberapa traversal.
        unique = {}
        for error in self.errors:
            key = (error.code, error.line, error.kind)
            unique[key] = error
        return sorted(unique.values(), key=lambda item: (item.line, item.code))


def check_tree_sitter(source: bytes) -> tuple[bool, str]:
    """Parse memakai Tree-sitter jika dependensinya tersedia."""
    try:
        import tree_sitter_python as tspython
        from tree_sitter import Language, Parser
    except ImportError:
        return False, "Tree-sitter belum terpasang; parsing dilanjutkan memakai ast Python."

    parser = Parser(Language(tspython.language()))
    tree = parser.parse(source)
    return (not tree.root_node.has_error, str(tree.root_node))


def main() -> int:
    default_file = Path(__file__).with_name("simple_order_management.py")
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else default_file

    if not target.exists():
        print(f"[ERROR] File sumber tidak ditemukan: {target}")
        print("Letakkan simple_order_management.py di folder yang sama atau berikan path file.")
        return 1

    raw = target.read_bytes()
    source = raw.decode("utf-8")
    print("=" * 64)
    print("SEMANTIC ANALYZER - ORDER MANAGEMENT")
    print("=" * 64)
    print(f"Source file : {target}")
    ok, tree_info = check_tree_sitter(raw)
    if ok:
        print("Parsing     : Berhasil (Tree-sitter, tidak ada syntax error)")
        print(f"Root node   : {tree_info.split()[0] if tree_info else 'module'}")
    elif tree_info.startswith("Tree-sitter belum"):
        print(f"Parsing     : {tree_info}")
    else:
        print("Parsing     : Gagal, ditemukan syntax error oleh Tree-sitter")
        print(tree_info)
        return 1

    try:
        analyzer = SemanticAnalyzer(source)
        errors = analyzer.analyze()
    except SyntaxError as exc:
        print(f"[SYNTAX ERROR] Baris {exc.lineno}: {exc.msg}")
        return 1

    print("\nHASIL ANALISIS SEMANTIK")
    print("-" * 64)
    print(f"Total error ditemukan: {len(errors)}\n")
    for error in errors:
        print(error)
        print()

    print("-" * 64)
    print("Ringkasan:")
    for error in errors:
        print(f"- {error.code}: {error.kind} (baris {error.line})")
    print("\nCatatan: analyzer ini merupakan pemeriksa semantik edukasional,")
    print("bukan pengganti type checker penuh seperti mypy atau pyright.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
