# Praktikum 4 — Implementasi Interpreter DSL dengan Lark

## 1. Deskripsi

Praktikum 4 berfokus pada pembuatan parser dan pemeriksa tipe data (*type checker*) untuk bahasa sederhana atau **Domain Specific Language (DSL)** menggunakan library Lark pada Python.

DSL yang dibuat mendukung deklarasi variabel, tipe data `int` dan `float`, operasi aritmetika, penggunaan variabel, serta pernyataan `return`.

Program tidak hanya memeriksa apakah sintaks DSL sudah benar, tetapi juga melakukan pemeriksaan semantik sederhana, seperti kesesuaian tipe data dan penggunaan variabel yang telah dideklarasikan.

## 2. Tujuan Praktikum

Tujuan dari praktikum ini adalah:

1. Memahami proses pembuatan grammar untuk bahasa sederhana.
2. Mengimplementasikan parser menggunakan library Lark.
3. Memahami perbedaan pemeriksaan sintaks dan pemeriksaan semantik.
4. Membuat pemeriksa tipe data untuk ekspresi aritmetika.
5. Menggunakan *symbol table* untuk mencatat variabel yang telah dideklarasikan.
6. Menguji program menggunakan contoh DSL yang valid maupun tidak valid.

## 3. Struktur Folder

```text
praktikum4/
├── grammar.lark
├── interpreter.py
├── test_grammar.py
├── contoh.dsl
├── uji_error.dsl
├── hasil_pengujian.txt
└── README.md
```

Keterangan:

| File | Fungsi |
|---|---|
| `grammar.lark` | Berisi aturan grammar untuk DSL. |
| `interpreter.py` | Melakukan parsing dan pemeriksaan tipe data. |
| `test_grammar.py` | Menguji grammar menggunakan beberapa kasus pengujian. |
| `contoh.dsl` | Berisi contoh program DSL yang valid. |
| `uji_error.dsl` | Berisi contoh program DSL untuk pengujian kesalahan. |
| `hasil_pengujian.txt` | Dokumentasi hasil pengujian program. |
| `README.md` | Dokumentasi praktikum. |

## 4. Grammar DSL

Grammar dibuat menggunakan format Lark pada file `grammar.lark`.

DSL yang dibuat memiliki aturan utama sebagai berikut:

- `declaration`: deklarasi variabel menggunakan kata kunci `let`.
- `return_stmt`: pernyataan untuk mengembalikan nilai.
- `expr`: ekspresi penjumlahan dan pengurangan.
- `term`: ekspresi perkalian dan pembagian.
- `atom`: nilai angka, variabel, atau ekspresi di dalam tanda kurung.
- `TYPE`: tipe data yang didukung, yaitu `int` dan `float`.
- `NAME`: nama variabel.

Contoh sintaks DSL:

```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

Grammar juga mengatur prioritas operasi aritmetika. Operasi perkalian dan pembagian memiliki prioritas lebih tinggi daripada penjumlahan dan pengurangan.

## 5. Implementasi Interpreter

Interpreter dibuat menggunakan Python dan library Lark.

Komponen utama pada `interpreter.py` adalah:

### a. Parser

Parser membaca aturan dari `grammar.lark`, kemudian menggunakan parser jenis LALR untuk memeriksa struktur sintaks DSL.

### b. TypeChecker

Kelas `TypeChecker` menggunakan `Transformer` dari Lark untuk menelusuri hasil parsing dan melakukan pemeriksaan tipe data.

Pemeriksaan yang dilakukan meliputi:

- Mengenali tipe data bilangan bulat (`int`).
- Mengenali tipe data bilangan desimal (`float`).
- Memeriksa apakah variabel sudah dideklarasikan.
- Memeriksa kesesuaian tipe data pada deklarasi.
- Memeriksa tipe data pada operasi aritmetika.
- Memeriksa kesesuaian tipe data pada pernyataan `return`.
- Mencegah deklarasi ulang variabel dengan nama yang sama.

### c. Symbol Table

Program menggunakan dictionary sebagai *symbol table* untuk menyimpan nama variabel dan tipe datanya.

Contoh:

```python
self.symbols = {
    "jumlah": "int",
    "harga": "float",
    "total": "float"
}
```

Dengan adanya *symbol table*, program dapat mengetahui tipe data suatu variabel ketika variabel tersebut digunakan dalam ekspresi.

### d. Pemeriksaan Operasi Aritmetika

Program mendukung operasi:

| Operator | Operasi | Hasil |
|---|---|---|
| `+` | Penjumlahan | `int` atau `float` |
| `-` | Pengurangan | `int` atau `float` |
| `*` | Perkalian | `int` atau `float` |
| `/` | Pembagian | `float` |

Jika salah satu operand bertipe `float`, hasil operasi aritmetika selain pembagian akan bertipe `float`. Operasi pembagian menghasilkan tipe `float`.

### e. Penanganan Error

Program membedakan beberapa jenis kesalahan:

- **Syntax Error**: terjadi ketika struktur kode DSL tidak sesuai dengan aturan grammar.
- **Type Error**: terjadi ketika tipe data tidak sesuai atau terdapat penggunaan variabel yang belum dideklarasikan.
- **Error lainnya**: digunakan untuk menangani kesalahan lain yang terjadi selama proses pemeriksaan.

## 6. Instalasi dan Cara Menjalankan

### a. Persiapan

Pastikan Python sudah terpasang pada komputer.

Install library Lark dengan perintah:

```bash
python -m pip install lark
```

### b. Menjalankan Interpreter

Masuk ke direktori `praktikum4`, kemudian jalankan:

```bash
python interpreter.py
```

Perintah tersebut menjalankan contoh DSL bawaan yang terdapat pada fungsi `main()`.

Untuk menjalankan file DSL tertentu:

```bash
python interpreter.py contoh.dsl
```

### c. Menjalankan Pengujian Grammar

Jalankan perintah:

```bash
python test_grammar.py
```

Pengujian ini digunakan untuk memastikan grammar dapat menerima sintaks yang valid dan menolak sintaks yang tidak sesuai aturan.

## 7. Contoh Program DSL

Berikut contoh program DSL yang valid:

```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

Program tersebut melakukan deklarasi tiga variabel. Variabel `jumlah` bertipe `int`, `harga` bertipe `float`, dan `total` bertipe `float` karena hasil perkalian kedua variabel tersebut bertipe `float`.

## 8. Pengujian

Pengujian dilakukan untuk memastikan parser dan pemeriksa tipe data dapat menangani program DSL dengan benar.

### A. Pengujian Sintaks Valid

Input:

```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

Hasil yang diharapkan:

- Sintaks berhasil diparse.
- Seluruh variabel berhasil dideklarasikan.
- Pernyataan `return` sesuai dengan tipe data yang diharapkan.
- Pemeriksaan tipe data berhasil diselesaikan.

### B. Pengujian Sintaks Tidak Valid

Input:

```text
let jumlah int = 10
```

Hasil yang diharapkan:

Program menampilkan `SYNTAX ERROR` karena deklarasi variabel tidak menggunakan tanda titik dua (`:`) setelah nama variabel.

### C. Pengujian Ketidaksesuaian Tipe Data

Input:

```text
let angka: int = 2.5
```

Hasil yang diharapkan:

Program menampilkan `TYPE ERROR` karena variabel bertipe `int` menerima nilai bertipe `float`.

### D. Pengujian Variabel Belum Dideklarasikan

Input:

```text
let total: int = harga * 2
```

Hasil yang diharapkan:

Program menampilkan `TYPE ERROR` karena variabel `harga` belum dideklarasikan sebelumnya.

### E. Pengujian Ketidaksesuaian Tipe Return

Input:

```text
let angka: float = 2.5
return int angka
```

Hasil yang diharapkan:

Program menampilkan `TYPE ERROR` karena tipe data yang diharapkan adalah `int`, sedangkan ekspresi yang dikembalikan bertipe `float`.

### F. Pengujian Operasi Pembagian

Input:

```text
let a: int = 10
let b: int = 2
let hasil: float = a / b
return float hasil
```

Hasil yang diharapkan:

Program berhasil melakukan pemeriksaan karena operasi pembagian menghasilkan tipe data `float`.

### Dokumentasi Hasil Pengujian

Hasil pengujian lengkap dapat dilihat pada file `hasil_pengujian.txt`.

## 9. Perbandingan Praktikum 3 dan Praktikum 4

Praktikum 3 dan Praktikum 4 sama-sama membahas analisis kode, tetapi memiliki pendekatan dan fokus yang berbeda.

| Aspek | Praktikum 3 | Praktikum 4 |
|---|---|---|
| Fokus | Analisis semantik kode Python | Pembuatan interpreter DSL sederhana |
| Bahasa yang dianalisis | Python | DSL buatan sendiri |
| Teknologi | Tree-sitter dan Python AST | Lark dan Transformer |
| Input | File Python `simple_order_management.py` | File DSL |
| Pemeriksaan sintaks | Menggunakan parser Tree-sitter | Menggunakan parser Lark |
| Pemeriksaan semantik | Menganalisis pola kode Python tertentu | Memeriksa tipe data dan deklarasi variabel |
| Penyimpanan informasi variabel | Berdasarkan analisis AST | Menggunakan symbol table |
| Hasil | Menemukan pola atau kesalahan semantik pada kode Python | Menampilkan hasil parsing dan pemeriksaan tipe data DSL |

**Kesimpulan perbandingan:**

Pada Praktikum 3, analisis dilakukan terhadap kode Python yang sudah ada dengan memanfaatkan Tree-sitter dan Python AST untuk menemukan pola atau kesalahan semantik tertentu.

Sementara itu, Praktikum 4 mengembangkan bahasa sederhana sendiri menggunakan Lark. Program dibuat agar dapat membaca sintaks DSL, mengenali ekspresi, serta melakukan pemeriksaan tipe data dan deklarasi variabel.

Dengan demikian, Praktikum 3 lebih berfokus pada analisis kode yang sudah ada, sedangkan Praktikum 4 berfokus pada pembuatan parser dan pemeriksa semantik untuk bahasa sederhana.

## 10. Kesimpulan

Berdasarkan praktikum yang telah dilakukan, dapat disimpulkan bahwa library Lark dapat digunakan untuk membangun parser bagi bahasa sederhana dengan aturan grammar yang ditentukan sendiri.

Melalui implementasi `interpreter.py`, program dapat melakukan parsing terhadap DSL, mengenali deklarasi variabel, memproses operasi aritmetika, serta memeriksa kesesuaian tipe data menggunakan *symbol table*.

Pengujian menunjukkan bahwa program dapat menerima sintaks yang valid, mendeteksi kesalahan sintaks, menemukan ketidaksesuaian tipe data, dan mengenali penggunaan variabel yang belum dideklarasikan.

Praktikum ini memberikan pemahaman mengenai hubungan antara grammar, parsing, syntax tree, dan pemeriksaan semantik dalam proses pembuatan bahasa pemrograman sederhana.