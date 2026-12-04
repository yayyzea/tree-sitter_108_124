# Hasil Pengujian Praktikum 4 — DSL Numerik dengan EBNF dan Lark

## 1. Pengujian grammar dan parse tree: program valid

**Perintah**
```bash
python interpreter.py contoh.dsl
```

**Input (`contoh.dsl`)**
```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

**Hasil aktual**
```text
=== PEMERIKSAAN DSL ===
[OK] Sintaks berhasil diparse.

=== PARSE TREE ===
start
  declaration
    jumlah
    int
    int_number  10
  declaration
    harga
    float
    float_number        2.5
  declaration
    total
    float
    mul
      variable  jumlah
      variable  harga
  return_stmt
    float
    variable    total

[PASS] Variabel 'jumlah' dideklarasikan sebagai int (ekspresi: int).
[PASS] Variabel 'harga' dideklarasikan sebagai float (ekspresi: float).
[PASS] Variabel 'total' dideklarasikan sebagai float (ekspresi: float).
[PASS] Return sesuai: float (ekspresi: float).

[BERHASIL] Pemeriksaan tipe data selesai.
Symbol table: {'jumlah': 'int', 'harga': 'float', 'total': 'float'}
```

**Analisis:** Parser Lark mengenali deklarasi variabel, literal numerik, operasi perkalian, dan return. Interpreter kemudian menginferensikan tipe setiap ekspresi dan menyimpan tipe variabel pada symbol table.

## 2. Pengujian ketidakcocokan tipe

**Perintah**
```bash
python interpreter.py uji_error.dsl
```

**Input**
```text
let a: int = 10
let b: float = 2.5
let hasil: int = a + b
return int hasil
```

**Hasil aktual**
```text
=== PEMERIKSAAN DSL ===
[OK] Sintaks berhasil diparse.

=== PARSE TREE ===
start
  declaration
    a
    int
    int_number  10
  declaration
    b
    float
    float_number        2.5
  declaration
    hasil
    int
    add
      variable  a
      variable  b
  return_stmt
    int
    variable    hasil


[SEMANTIC ERROR] Variabel 'hasil' bertipe int, tetapi ekspresinya bertipe float.
```

**Analisis:** Parsing tetap berhasil karena struktur DSL sesuai grammar. Kesalahan baru ditemukan pada tahap semantik: ekspresi `a + b` bertipe `float`, sedangkan `hasil` dideklarasikan sebagai `int`. Aturan implementasi mengizinkan pelebaran `int` ke `float`, tetapi menolak penyempitan `float` ke `int`.

## 3. Pengujian variabel belum dideklarasikan

**Perintah**
```bash
python interpreter.py uji_variabel_tidak_dikenal.dsl
```

**Input**
```text
let total: int = harga * 2
return int total
```

**Hasil aktual**
```text
=== PEMERIKSAAN DSL ===
[OK] Sintaks berhasil diparse.

=== PARSE TREE ===
start
  declaration
    total
    int
    mul
      variable  harga
      int_number        2
  return_stmt
    int
    variable    total


[SEMANTIC ERROR] Variabel 'harga' belum dideklarasikan.
```

**Analisis:** Struktur sintaks diterima, tetapi interpreter tidak menemukan `harga` di symbol table saat ekspresi dievaluasi.

## 4. Pengujian kesalahan sintaks

**Perintah**
```bash
python interpreter.py uji_sintaks_error.dsl
```

**Input**
```text
let jumlah int = 10
return int jumlah
```

**Hasil aktual**
```text
=== PEMERIKSAAN DSL ===

[SYNTAX ERROR] Sintaks DSL tidak valid.
let jumlah int = 10
           ^

```

**Analisis:** Parser mengharapkan tanda titik dua setelah nama variabel. Karena tanda tersebut tidak ada, input ditolak pada tahap parsing dan pemeriksaan semantik tidak dijalankan.

## 5. Pengujian otomatis

**Perintah**
```bash
python -m unittest -v test_grammar.py
```

**Hasil aktual**
```text
test_division_returns_float (test_grammar.DSLTests.test_division_returns_float) ... ok
test_duplicate_declaration (test_grammar.DSLTests.test_duplicate_declaration) ... ok
test_float_cannot_narrow_to_int (test_grammar.DSLTests.test_float_cannot_narrow_to_int) ... ok
test_int_can_widen_to_float (test_grammar.DSLTests.test_int_can_widen_to_float) ... ok
test_missing_colon_is_syntax_error (test_grammar.DSLTests.test_missing_colon_is_syntax_error) ... ok
test_missing_return (test_grammar.DSLTests.test_missing_return) ... ok
test_mixed_expression_is_float (test_grammar.DSLTests.test_mixed_expression_is_float) ... ok
test_operator_precedence_and_parentheses (test_grammar.DSLTests.test_operator_precedence_and_parentheses) ... ok
test_return_type_mismatch (test_grammar.DSLTests.test_return_type_mismatch) ... ok
test_unary_minus_and_comments (test_grammar.DSLTests.test_unary_minus_and_comments) ... ok
test_undefined_variable (test_grammar.DSLTests.test_undefined_variable) ... ok
test_valid_int_float (test_grammar.DSLTests.test_valid_int_float) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.007s

```

Dua belas pengujian mencakup:
1. Program valid dengan `int` dan `float`.
2. Promosi tipe `int` menjadi `float`.
3. Penolakan konversi implisit `float` menjadi `int`.
4. Operasi dengan operand campuran.
5. Pembagian yang menghasilkan `float`.
6. Variabel yang belum dideklarasikan.
7. Deklarasi ulang variabel.
8. Ketidakcocokan tipe return.
9. Kesalahan sintaks karena tanda titik dua hilang.
10. Program tanpa return.
11. Prioritas operator dan tanda kurung.
12. Unary minus dan komentar.

## 6. Kesimpulan

Grammar EBNF telah diterjemahkan menjadi grammar Lark dan digunakan untuk menghasilkan parse tree. Pengujian menunjukkan bahwa parser dapat menerima program DSL yang sesuai grammar serta menolak program dengan kesalahan sintaks.

Interpreter memproses parse tree untuk melakukan pemeriksaan tipe numerik `int` dan `float`. Pemeriksaan dilakukan menggunakan inferensi tipe ekspresi dan symbol table. Dengan demikian, implementasi memisahkan pemeriksaan sintaks dari pemeriksaan semantik: input dapat lolos parsing tetapi tetap ditolak oleh interpreter jika tipe atau penggunaan variabel tidak sesuai aturan.
