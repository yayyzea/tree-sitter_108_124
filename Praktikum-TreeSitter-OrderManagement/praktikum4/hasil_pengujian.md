# HASIL PENGUJIAN GRAMMAR DAN INTERPRETER DSL LARK
## Praktikum 4 – Pemeriksaan Tipe Data

# PENGUJIAN GRAMMAR

### A. Pengujian Program Valid

**Kode DSL:**
```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

**Hasil:**

[BERHASIL] Program valid berhasil diparse.

**Parse Tree:**
```text
start
  declaration
    jumlah
    int
    int_number  10
  declaration
    harga
    float
    float_number  2.5
  declaration
    total
    float
    mul
      variable  jumlah
      variable  harga
  return_stmt
    float
    variable  total
```

Parser menghasilkan Parse Tree yang terdiri dari:
- `declaration` untuk deklarasi variabel.
- `int_number` untuk nilai integer.
- `float_number` untuk nilai float.
- `mul` untuk operasi perkalian.
- `return_stmt` untuk pernyataan return.

**Kesimpulan:**

Grammar berhasil mengenali struktur program DSL yang valid.

### B. Pengujian Kesalahan Sintaks

**Kode DSL:**
```text
let jumlah int = 10
```

**Hasil:**

[BERHASIL] Kesalahan sintaks berhasil dideteksi.

```text
Unexpected token Token('NAME', 'int') at line 2, column 12.
Expected one of:
    * COLON
Previous tokens: [Token('NAME', 'jumlah')]
```

Parser menemukan token `NAME` berupa `int`, padahal tanda titik dua (`:`) diharapkan setelah nama variabel.

**Kesimpulan:**

Grammar berhasil mendeteksi kesalahan sintaks berupa tanda titik dua yang hilang pada deklarasi variabel.

### C. Pengujian Ketidakcocokan Tipe

**Kode DSL:**
```text
let angka: int = 2.5
```

**Hasil:**
```text
[INFO] Sintaks berhasil diparse.
[INFO] Deklarasi int menerima nilai float secara sintaks.
[INFO] Pemeriksaan semantik diperlukan untuk mendeteksi
ketidakcocokan tipe.
```

**Kesimpulan:**

Grammar menerima struktur sintaks tersebut karena pemeriksaan kecocokan tipe belum dilakukan pada tahap parsing. Diperlukan pemeriksaan semantik untuk memastikan nilai yang diberikan sesuai dengan tipe variabel.

---

# PENGUJIAN INTERPRETER

### D. Pengujian Interpreter dengan Program Valid

**Kode DSL:**
```text
let jumlah: int = 10
let harga: float = 2.5
let total: float = jumlah * harga
return float total
```

**Perintah:**
```powershell
python interpreter.py contoh.dsl
```

**Hasil:**
```text
[OK] Sintaks berhasil diparse.
[OK] Variabel 'jumlah' dideklarasikan sebagai int.
[OK] Variabel 'harga' dideklarasikan sebagai float.
[OK] Variabel 'total' dideklarasikan sebagai float.
[OK] Return sesuai: float.

[BERHASIL] Pemeriksaan tipe data selesai.
Symbol table: {'jumlah': 'int', 'harga': 'float', 'total': 'float'}
```

**Kesimpulan:**

Interpreter berhasil mem-parsing program, mengenali deklarasi variabel, memeriksa operasi perkalian, dan memastikan tipe return sesuai.

### E. Pengujian Ketidakcocokan Tipe Data

**Kode DSL pada `uji_error.dsl`:**
```text
let a: int = 10
let b: float = 2.5
let hasil: int = a + b
return int hasil
```

**Perintah:**
```powershell
python interpreter.py uji_error.dsl
```

**Hasil:**
```text
[OK] Sintaks berhasil diparse.
[OK] Variabel 'a' dideklarasikan sebagai int.
[OK] Variabel 'b' dideklarasikan sebagai float.

[TYPE ERROR] Ketidakcocokan tipe: diharapkan int, tetapi ditemukan float.
```

**Analisis:**

Variabel `a` memiliki tipe `int`, sedangkan variabel `b` memiliki tipe `float`. Operasi penjumlahan antara kedua variabel tersebut menghasilkan tipe `float`. Namun, variabel `hasil` dideklarasikan sebagai `int`.

Interpreter berhasil mendeteksi ketidakcocokan antara tipe hasil operasi dan tipe variabel yang dideklarasikan.

**Kesimpulan:**

Interpreter berhasil mendeteksi ketidakcocokan tipe data ketika hasil operasi numerik bertipe `float` dimasukkan ke variabel bertipe `int`.

### F. Pengujian Variabel Belum Dideklarasikan

**Kode DSL:**
```text
let total: int = harga * 2
```

**Hasil:**
```text
[OK] Sintaks berhasil diparse.

[TYPE ERROR] Variabel 'harga' belum dideklarasikan.
```

**Kesimpulan:**

Interpreter dapat mendeteksi penggunaan variabel yang belum dideklarasikan melalui pemeriksaan symbol table.

### G. Pengujian Return Type Mismatch

**Kode DSL:**
```text
let angka: float = 2.5
return int angka
```

**Hasil:**
```text
[OK] Sintaks berhasil diparse.

[TYPE ERROR] Ketidakcocokan tipe: diharapkan int, tetapi ditemukan float.
```

**Kesimpulan:**

Interpreter dapat mendeteksi ketidaksesuaian antara tipe return yang diminta dengan tipe ekspresi yang dikembalikan.

### H. Pengujian Operasi Pembagian

**Kode DSL:**
```text
let a: int = 10
let b: int = 2
let hasil: float = a / b
return float hasil
```

**Hasil yang diharapkan:**
```text
[OK] Sintaks berhasil diparse.
[OK] Variabel 'a' dideklarasikan sebagai int.
[OK] Variabel 'b' dideklarasikan sebagai int.
[OK] Variabel 'hasil' dideklarasikan sebagai float.
[OK] Return sesuai: float.

[BERHASIL] Pemeriksaan tipe data selesai.
```

**Kesimpulan:**

Interpreter mengenali operasi pembagian sebagai operasi yang menghasilkan tipe `float`, meskipun kedua operand bertipe `int`.

---

# I. KESIMPULAN AKHIR

Berdasarkan pengujian yang telah dilakukan, grammar DSL menggunakan EBNF dan library Lark berhasil mengenali struktur program yang valid serta mendeteksi kesalahan sintaks.

Implementasi interpreter melengkapi grammar dengan pemeriksaan semantik sederhana terhadap tipe data `int` dan `float`.

Interpreter memiliki kemampuan untuk:
1. Memeriksa deklarasi variabel.
2. Memeriksa operasi aritmetika.
3. Mendeteksi ketidakcocokan tipe data.
4. Mendeteksi variabel yang belum dideklarasikan.
5. Memeriksa kesesuaian tipe return.

Dengan demikian, grammar dan interpreter dapat bekerja bersama untuk melakukan parsing serta pemeriksaan tipe data pada DSL sederhana.

Pengujian menunjukkan bahwa parsing sintaks dan pemeriksaan semantik merupakan dua tahapan berbeda yang saling melengkapi. Grammar bertugas mengenali struktur program, sedangkan interpreter bertugas melakukan pemeriksaan tipe dan penggunaan variabel.