from lark import Lark

# Membaca grammar DSL
with open("grammar.lark", "r") as file:
    grammar = file.read()

# Membuat parser Lark
parser = Lark(grammar, parser="lalr")

# Contoh program DSL yang valid
program_valid = """
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
"""

# Contoh program DSL yang tidak valid
program_invalid = """
let jumlah int = 10
"""

print("=== PENGUJIAN GRAMMAR DSL LARK ===")

try:
    tree = parser.parse(program_valid)
    print("\n[BERHASIL] Program valid berhasil diparse.")
    print("\nParse Tree:")
    print(tree.pretty())
except Exception as error:
    print("\n[GAGAL] Program valid tidak berhasil diparse.")
    print(error)

try:
    parser.parse(program_invalid)
    print("\n[PERINGATAN] Program tidak valid diterima parser.")
except Exception as error:
    print("\n[BERHASIL] Kesalahan sintaks berhasil dideteksi.")
    print(error)

# Program dengan sintaks benar, tetapi tipe data tidak cocok
program_type_error = """
let angka: int = 2.5
"""

print("\n=== PENGUJIAN KETIDAKCOCOKAN TIPE ===")

try:
    tree = parser.parse(program_type_error)
    print("[INFO] Sintaks berhasil diparse.")
    print("[INFO] Deklarasi int menerima nilai float secara sintaks.")
    print("[INFO] Pemeriksaan semantik diperlukan untuk mendeteksi ketidakcocokan tipe.")
except Exception as error:
    print("[GAGAL] Sintaks tidak valid.")
    print(error)