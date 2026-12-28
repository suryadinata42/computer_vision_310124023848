# Panduan Belajar dari 0: Penjelasan Baris demi Baris `deteksi.py`

Dokumen ini menjelaskan **`deteksi.py` (Baris 1 sampai Baris 174)** dari nol secara lengkap dan bertahap, menggunakan **istilah resmi pemrograman Python** sekaligus penjelasan sederhananya, supaya Anda tidak hanya bisa membaca kodenya, tetapi juga bisa **menjelaskannya dengan bahasa teknis yang tepat** saat presentasi atau ditanya dosen.

---

## Bagian 0 — Kamus Istilah Pemrograman Python (Wajib Baca Sebelum Masuk ke Kode)

1. **Module & `import`**
   - **Module** adalah file berisi kumpulan fungsi/alat siap pakai (bawaan Python seperti `os`, `time`, `datetime`, atau pustaka eksternal seperti `pandas`, `ultralytics`).
   - `import nama_modul` meminjam seluruh modul, sedangkan `from nama_modul import nama_alat` hanya mengambil satu alat spesifik dari modul tersebut.
2. **Variabel & Konstanta**
   - **Variabel** adalah wadah di memori untuk menyimpan data (contoh: `total_bird = 0`). Tanda `=` disebut **assignment operator** (memasukkan nilai di kanan ke variabel di kiri).
   - **Konstanta** adalah variabel yang nilainya disepakati **tidak diubah** selama program berjalan; penulisannya memakai HURUF BESAR semua (contoh: `NIM`, `CONF_THRESHOLD`).
3. **Tipe Data Dasar (*Primitive Data Types*)**
   - **`str` (String)**: Teks di dalam tanda kutip, misal `"foto"` atau `'yolo11n'`. Jika ada huruf `f` di depan (`f"NIM: {NIM}"`), disebut **f-string** (*formatted string*) untuk menyisipkan nilai variabel langsung ke dalam teks.
   - **`int` (Integer)**: Bilangan bulat tanpa koma, misal `0`, `14`, `68`.
   - **`float`**: Bilangan desimal (berkoma memakai titik), misal `0.20`, `0.0`, `1000.0`.
   - **`bool` (Boolean)**: Nilai logika yang hanya punya dua kemungkinan: `True` (benar) atau `False` (salah).
4. **Struktur Data (*Data Structures*)**
   - **`list` (`[...]`)**: Kumpulan data berurutan yang isinya **bisa ditambah/diubah** (*mutable*). Tiap isi disebut **elemen**, dan posisinya disebut **index** yang selalu dimulai dari **`0`** (elemen pertama = `[0]`, kedua = `[1]`, dst.).
   - **`tuple` (`(...)`)**: Mirip `list`, tetapi isinya **tetap / tidak bisa diubah** (*immutable*), contoh: `(".jpg", ".jpeg", ".png", ".webp")`.
   - **`dict` / Dictionary (`{key: value}`)**: Kumpulan pasangan **key** (kunci/label unik) dan **value** (nilainya). Untuk mengambil value, kita panggil pakai key-nya: `nama_dict["nama_key"]`.
5. **Function (`def`), Parameter, Argumen, & Return Value**
   - **Function (Fungsi)** dibuat dengan kata kunci `def nama_fungsi(parameter):`.
   - **Parameter** adalah variabel penerima yang ditulis di dalam kurung saat **mendefinisikan** fungsi (`def tulis_log(pesan):` → `pesan` adalah *parameter*).
   - **Default Parameter** adalah parameter yang sudah diberi nilai bawaan (`def simpan_csv(data_hasil, path_csv=FILE_CSV):` → jika `path_csv` tidak diisi saat dipanggil, otomatis memakai `FILE_CSV`).
   - **Argumen** adalah nilai nyata yang dikirim saat **memanggil** fungsi (`tulis_log("Halo")` → `"Halo"` adalah *argumen*). Argumen terbagi dua:
     - *Positional argument*: dikirim sesuai urutan posisi (`simpan_csv(data_hasil, FILE_CSV)`).
     - *Keyword argument*: dikirim dengan menyebut nama parameternya (`source=path_foto, conf=conf`).
   - **`return`**: Mengakhiri fungsi dan mengirimkan hasil (**return value**) kembali ke pemanggilnya.
   - **Method**: Fungsi yang menempel pada suatu objek, dipanggil memakai tanda titik (`.`), misalnya `nama_file.lower()` atau `data_hasil.append(...)`.
6. **Alur Kontrol (*Control Flow*)**
   - **Conditional (`if`)**: Menjalankan blok kode hanya jika kondisi bernilai `True`.
   - **Loop / Iterasi (`for x in koleksi:`)**: Mengulang blok kode untuk setiap elemen di dalam `list`/`tuple`/`dict`.
   - **List Comprehension (`[hasil for x in koleksi if syarat]`)**: Cara ringkas Python untuk membuat `list` baru dari perulangan `for` + penyaringan `if` dalam 1 baris.
   - **Ternary Expression (`nilai_A if kondisi else nilai_B`)**: Bentuk `if/else` satu baris untuk memilih satu dari dua nilai.
   - **Context Manager (`with ... as ...:`)**: Cara aman membuka resource (seperti file atau penulis Excel) agar otomatis ditutup kembali begitu blok `with` selesai.

---

## Penjelasan Baris demi Baris (`deteksi.py`)

### Bagian 1 — Identitas Mahasiswa & Waktu Eksekusi Otomatis (Baris 1–12)

```python
from datetime import datetime

# 1. Identitas Mahasiswa & Waktu Eksekusi Otomatis
NIM = "310124023848"
WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
print("NIM  :", NIM)
print("Waktu:", WAKTU_MULAI)

import os
import time
import pandas as pd
from ultralytics import YOLO
```

- **Baris 1 (`from datetime import datetime`)**: Mengimpor class `datetime` dari modul standar Python `datetime` untuk membaca tanggal dan waktu sistem.
- **Baris 3 (`# 1. Identitas...`)**: **Komentar** (*comment*) yang diawali `#`; diabaikan oleh interpreter Python, hanya sebagai penanda bagian bagi pembaca.
- **Baris 4 (`NIM = "310124023848"`)**: Mendeklarasikan konstanta `NIM` bertipe **`str`** (string) berisi NIM mahasiswa.
- **Baris 5 (`WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")`)**:
  - Memanggil method `datetime.now()` untuk mengambil tanggal & jam lokal saat ini.
  - Lalu memanggil method `.strftime(...)` (*string format time*) dengan argumen format string: `%d` (tanggal 2 digit), `%m` (bulan 2 digit), `%Y` (tahun 4 digit), `%H` (jam 00–23), `%M` (menit), `%S` (detik).
  - Return value-nya (string seperti `"28-12-2026 21:20:00"`) disimpan ke konstanta `WAKTU_MULAI`.
- **Baris 6 (`print("NIM  :", NIM)`)**: Memanggil *built-in function* `print()` dengan 2 *positional argument* untuk mencetak teks label dan isi variabel `NIM` ke terminal.
- **Baris 7 (`print("Waktu:", WAKTU_MULAI)`)**: Mencetak label dan isi variabel `WAKTU_MULAI` ke terminal tepat saat skrip dimulai (sebagai bukti autentikasi eksekusi).
- **Baris 9 (`import os`)**: Mengimpor modul standar `os` (*Operating System*) untuk manipulasi direktori dan path file (`isdir`, `listdir`, `makedirs`, `path.join`).
- **Baris 10 (`import time`)**: Mengimpor modul standar `time` untuk mengukur durasi inferensi secara presisi menggunakan `time.perf_counter()`.
- **Baris 11 (`import pandas as pd`)**: Mengimpor library `pandas` dengan **alias** `pd` (supaya lebih singkat saat ditulis) untuk mengolah data tabel (`DataFrame`) dan ekspor ke CSV/Excel.
- **Baris 12 (`from ultralytics import YOLO`)**: Mengimpor class `YOLO` dari library `ultralytics` untuk memuat model pretrained YOLO11 dan menjalankan prediksi deteksi objek.

---

### Bagian 2 — Konfigurasi Folder, File Output, & Daftar Model (Baris 14–30)

```python
# 2. Konfigurasi Folder, File Output, & Daftar Model
DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
FILE_CSV = "hasil_perbandingan_yolo.csv"
FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"
FILE_LOG = "riwayat_log.txt"
CONF_THRESHOLD = 0.20

DAFTAR_MODEL = [
    ("yolo11n", "yolo11n.pt", "YOLO11n (Nano)"),
    ("yolo11s", "yolo11s.pt", "YOLO11s (Small)"),
]

MAP_FOLDER_MODEL = {
    "yolo11n": os.path.join(FOLDER_HASIL, "yolo11n"),
    "yolo11s": os.path.join(FOLDER_HASIL, "yolo11s"),
}
```

- **Baris 15–19**: Mendeklarasikan 5 konstanta bertipe **`str`** untuk nama folder input (`"foto"`), folder output (`"hasil_foto"`), nama file CSV, nama file Excel, dan nama file log teks.
- **Baris 20 (`CONF_THRESHOLD = 0.20`)**: Konstanta bertipe **`float`** yang menentukan ambang batas keyakinan (*confidence threshold*) minimal deteksi sebesar `0.20` (20%). Deteksi di bawah `0.20` akan dibuang oleh YOLO.
- **Baris 22–25 (`DAFTAR_MODEL = [...]`)**: Struktur data **`list` of `tuple`**.
  - List ini punya 2 elemen (index `0` dan index `1`).
  - Masing-masing elemen adalah **tuple** berisi 3 string: `(kode_model, file_weight, label_tampil)`.
    - Elemen 0: `("yolo11n", "yolo11n.pt", "YOLO11n (Nano)")`
    - Elemen 1: `("yolo11s", "yolo11s.pt", "YOLO11s (Small)")`
- **Baris 27–30 (`MAP_FOLDER_MODEL = {...}`)**: Struktur data **`dictionary`** yang memetakan nama model ke alamat folder simpan fotonya:
  - **Key** `"yolo11n"` → **Value** `os.path.join(FOLDER_HASIL, "yolo11n")` (menghasilkan `"hasil_foto\\yolo11n"` di Windows).
  - **Key** `"yolo11s"` → **Value** `os.path.join(FOLDER_HASIL, "yolo11s")` (menghasilkan `"hasil_foto\\yolo11s"` di Windows).
  - `os.path.join(...)` dipakai agar tanda pemisah folder (`\` di Windows, `/` di Linux/Mac) selalu otomatis benar.

---

### Bagian 3 — Fungsi Bantu: Logging, Kategori Foto, & Rekap Statistik (Baris 33–63)

#### 3A. Fungsi `tulis_log` (Baris 34–39)
```python
def tulis_log(pesan):
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = f"[{waktu}] {pesan}\n"
    with open(FILE_LOG, "a", encoding="utf-8") as f:
        f.write(baris)
    print(baris, end="")
```
- **Baris 34 (`def tulis_log(pesan):`)**: Mendefinisikan fungsi `tulis_log` dengan 1 **parameter** wajib bernama `pesan`.
- **Baris 35**: Membuat variabel lokal `waktu` berisi timestamp format `YYYY-MM-DD HH:MM:SS`.
- **Baris 36**: Membuat **f-string** `baris` yang menggabungkan `[waktu]`, spasi, isi parameter `pesan`, dan karakter newline `\n` (pindah baris).
- **Baris 37 (`with open(FILE_LOG, "a", encoding="utf-8") as f:`)**:
  - Membuka file `riwayat_log.txt` menggunakan **context manager** `with`.
  - Argumen `"a"` (*append mode*) membuat file jika belum ada, dan menambahkan teks di baris paling akhir tanpa menimpa isi lama.
  - Keyword argument `encoding="utf-8"` memastikan encoding teks standar internasional.
  - Objek file tersebut diberi nama variabel sementara `f` dan akan otomatis tertutup setelah baris 38 selesai.
- **Baris 38 (`f.write(baris)`)**: Memanggil method `.write()` pada objek file `f` untuk menulis string `baris` ke dalam `riwayat_log.txt`.
- **Baris 39 (`print(baris, end="")`)**: Mencetak `baris` ke terminal. Keyword argument `end=""` menghilangkan newline tambahan dari `print()` karena `baris` sudah diakhiri `\n`.

#### 3B. Fungsi `kategori_foto` (Baris 42–45)
```python
def kategori_foto(nama_file):
    if nama_file.lower().startswith("a"):
        return "Luar Sangkar"
    return "Dalam Sangkar"
```
- **Baris 42 (`def kategori_foto(nama_file):`)**: Mendefinisikan fungsi dengan 1 **parameter** `nama_file` (bertipe `str`).
- **Baris 43 (`if nama_file.lower().startswith("a"):`)**:
  - Method chaining: `nama_file.lower()` mengubah semua huruf menjadi huruf kecil (agar *case-insensitive*, misal `"A1.jpg"` jadi `"a1.jpg"`), lalu `.startswith("a")` mengembalikan nilai **boolean** (`True` jika huruf depannya `"a"`, `False` jika tidak).
- **Baris 44 (`return "Luar Sangkar"`)**: Jika kondisi `if` bernilai `True`, fungsi langsung berhenti dan mengembalikan **return value** string `"Luar Sangkar"`.
- **Baris 45 (`return "Dalam Sangkar"`)**: Jika kondisi `if` tadi `False`, eksekusi lanjut ke baris ini dan mengembalikan `"Dalam Sangkar"`.

#### 3C. Fungsi `hitung_rekap_kondisi` (Baris 48–63)
```python
def hitung_rekap_kondisi(data_hasil, nama_model):
    baris_model = [r for r in data_hasil if r["Model"] == nama_model]

    def rata_terdeteksi(subset):
        terdeteksi = [r["Rata-rata Confidence"] for r in subset if r["Jumlah Bird"] > 0]
        avg = sum(terdeteksi) / len(terdeteksi) if terdeteksi else 0.0
        return avg, len(terdeteksi), len(subset)

    dalam = [r for r in baris_model if r["Kategori"] == "Dalam Sangkar"]
    luar = [r for r in baris_model if r["Kategori"] == "Luar Sangkar"]

    return {
        "all": rata_terdeteksi(baris_model),
        "dalam": rata_terdeteksi(dalam),
        "luar": rata_terdeteksi(luar),
    }
```
- **Baris 48**: Mendefinisikan fungsi dengan 2 **parameter**: `data_hasil` (berupa `list` of `dict`) dan `nama_model` (`str`, misal `"yolo11n"`).
- **Baris 49**: **List comprehension** — melakukan iterasi setiap dictionary `r` di `data_hasil`, memeriksa apakah **value** dari **key** `"Model"` sama dengan (`==`) `nama_model`. Hanya baris milik model tersebut yang masuk ke `baris_model`.
- **Baris 51 (`def rata_terdeteksi(subset):`)**: **Nested function** (fungsi lokal di dalam fungsi) dengan parameter `subset` (sebagian list baris foto). Tujuannya agar rumus hitung rata-rata tidak ditulis ulang 3 kali.
- **Baris 52**: List comprehension yang mengambil value dari key `"Rata-rata Confidence"` **hanya jika** value key `"Jumlah Bird"` lebih besar dari `0` (`> 0`). Foto gagal deteksi (`0`) tidak dihitung ke rata-rata confidence.
- **Baris 53 (`avg = sum(terdeteksi) / len(terdeteksi) if terdeteksi else 0.0`)**:
  - **Ternary expression**: jika list `terdeteksi` ada isinya (truthy), hitung `sum(terdeteksi)` (jumlah semua nilai) dibagi `/` `len(terdeteksi)` (banyaknya elemen). Jika kosong, hasilnya `0.0` (mencegah error pembagian dengan nol / `ZeroDivisionError`).
- **Baris 54 (`return avg, len(terdeteksi), len(subset)`)**: Mengembalikan sebuah **tuple** berisi 3 nilai:
  - Index `[0]`: `avg` (rata-rata confidence, `float`)
  - Index `[1]`: `len(terdeteksi)` (jumlah foto yang berhasil terdeteksi, `int`)
  - Index `[2]`: `len(subset)` (total foto pada kategori tersebut, `int`)
- **Baris 56–57**: Memfilter `baris_model` menjadi dua list terpisah menggunakan list comprehension berdasarkan key `"Kategori"`: `dalam` (`"Dalam Sangkar"`) dan `luar` (`"Luar Sangkar"`).
- **Baris 59–63**: Mengembalikan sebuah **dictionary** dengan 3 **key** (`"all"`, `"dalam"`, `"luar"`) yang masing-masing **value**-nya adalah tuple hasil pemanggilan `rata_terdeteksi(...)` dengan argumen `baris_model`, `dalam`, dan `luar`.

---

### Bagian 4 — Fungsi Export CSV & Excel (Baris 66–77)

```python
# 4. Fungsi Export CSV & Excel
def simpan_csv(data_hasil, path_csv=FILE_CSV):
    pd.DataFrame(data_hasil).to_csv(path_csv, index=False, encoding="utf-8")
    tulis_log(f"EXPORT CSV | Tersimpan: {path_csv}")


def simpan_excel(data_hasil, ringkasan_model, path_excel=FILE_EXCEL):
    with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:
        pd.DataFrame(data_hasil).to_excel(writer, sheet_name="Detail per Foto", index=False)
        pd.DataFrame(ringkasan_model).to_excel(writer, sheet_name="Ringkasan Model", index=False)
    tulis_log(f"EXPORT EXCEL | Tersimpan: {path_excel}")
```

- **Baris 67 (`def simpan_csv(data_hasil, path_csv=FILE_CSV):`)**: Mendefinisikan fungsi dengan 1 parameter wajib (`data_hasil`) dan 1 **default parameter** (`path_csv=FILE_CSV`).
- **Baris 68**:
  - `pd.DataFrame(data_hasil)` mengonversi `list` of `dict` menjadi objek tabel **DataFrame** (tiap **key** dictionary otomatis menjadi nama kolom, dan tiap elemen list menjadi satu baris).
  - `.to_csv(path_csv, index=False, encoding="utf-8")` mengekspor DataFrame ke file CSV. Keyword argument `index=False` mencegah Pandas menambahkan kolom nomor indeks `0, 1, 2...`.
- **Baris 69**: Memanggil `tulis_log(...)` dengan argumen f-string untuk mencatat riwayat ekspor CSV.
- **Baris 72 (`def simpan_excel(data_hasil, ringkasan_model, path_excel=FILE_EXCEL):`)**: Fungsi dengan 2 parameter wajib (`data_hasil`, `ringkasan_model`) dan 1 default parameter (`path_excel`).
- **Baris 73**: Membuka **context manager** `pd.ExcelWriter` dengan keyword argument `engine="openpyxl"` untuk menulis file `.xlsx` ke variabel `writer`.
- **Baris 74**: Menulis DataFrame `data_hasil` ke lembar kerja ke-1 lewat keyword argument `sheet_name="Detail per Foto"`, tanpa kolom indeks (`index=False`).
- **Baris 75**: Menulis DataFrame `ringkasan_model` ke lembar kerja ke-2 dengan `sheet_name="Ringkasan Model"`.
- **Baris 76**: Mencatat riwayat ekspor Excel ke `riwayat_log.txt`.

---

### Bagian 5 — Proses Utama Deteksi & Perbandingan Model (Baris 80–169)

#### 5A. Validasi Folder, Baca Daftar Foto, & Inisialisasi Variabel (Baris 80–99)
```python
def jalankan_deteksi(folder=DEFAULT_FOLDER_FOTO, conf=CONF_THRESHOLD, simpan=True):
    if not os.path.isdir(folder):
        tulis_log(f"ERROR | Folder '{folder}' tidak ditemukan.")
        return

    ekstensi = (".jpg", ".jpeg", ".png", ".webp")
    daftar_foto = sorted([f for f in os.listdir(folder) if f.lower().endswith(ekstensi)])
    if not daftar_foto:
        tulis_log(f"ERROR | Tidak ada file gambar di folder '{folder}'.")
        return

    if simpan:
        for dir_simpan in MAP_FOLDER_MODEL.values():
            os.makedirs(dir_simpan, exist_ok=True)

    data_hasil = []
    ringkasan_model = []
    rekap_akhir = []

    tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")
```
- **Baris 80**: Mendefinisikan fungsi utama `jalankan_deteksi` dengan 3 **default parameter**:
  - `folder=DEFAULT_FOLDER_FOTO` (`"foto"`)
  - `conf=CONF_THRESHOLD` (`0.20`)
  - `simpan=True` (boolean)
- **Baris 81–83**: **Guard clause** (pengecekan pengaman di awal). `os.path.isdir(folder)` mengecek apakah `folder` benar-benar direktori yang ada. Operator `not` membalik boolean-nya: jika folder **tidak ada**, tulis log error lalu jalankan `return` (menghentikan fungsi lebih awal).
- **Baris 85**: Mendefinisikan **tuple** `ekstensi` berisi akhiran format gambar yang valid.
- **Baris 86**:
  - `os.listdir(folder)` mengembalikan list semua nama file di dalam `folder`.
  - List comprehension menyaring file yang huruf kecilnya berakhiran salah satu elemen tuple `ekstensi`.
  - `sorted(...)` mengurutkan list tersebut secara alfabetis (A–Z).
- **Baris 87–89**: Guard clause kedua — jika `daftar_foto` kosong (`not daftar_foto` bernilai `True`), catat log error lalu keluar dengan `return`.
- **Baris 91–93**: Jika parameter boolean `simpan` bernilai `True`:
  - `MAP_FOLDER_MODEL.values()` mengambil semua **value** (alamat folder) dari dictionary `MAP_FOLDER_MODEL` (`hasil_foto/yolo11n` dan `hasil_foto/yolo11s`).
  - `os.makedirs(dir_simpan, exist_ok=True)` membuat folder beserta induknya jika belum ada; keyword argument `exist_ok=True` mencegah error jika folder sudah pernah dibuat sebelumnya.
- **Baris 95–97**: Menginisialisasi 3 **list kosong** (`[]`) untuk menampung hasil detail per foto (`data_hasil`), data ringkasan Excel (`ringkasan_model`), dan data cetak terminal (`rekap_akhir`).
- **Baris 99**: Memanggil `tulis_log(...)` untuk mencatat awal eksekusi beserta NIM, folder, jumlah foto (`len(daftar_foto)`), dan nilai `conf`.

#### 5B. Outer Loop (Iterasi Model) & Inner Loop (Iterasi Foto) (Baris 101–138)
```python
    for kode_model, file_weight, label_tampil in DAFTAR_MODEL:
        model = YOLO(file_weight)
        dir_simpan = MAP_FOLDER_MODEL[kode_model]
        total_bird = 0
        total_ms = 0.0

        for i, nama_file in enumerate(daftar_foto, start=1):
            path_foto = os.path.join(folder, nama_file)
            kat = kategori_foto(nama_file)

            t0 = time.perf_counter()
            results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)
            waktu_ms = (time.perf_counter() - t0) * 1000
            total_ms += waktu_ms

            if simpan:
                results[0].save(filename=os.path.join(dir_simpan, nama_file))

            bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]
            jml_bird = len(bird_confs)
            avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0
            total_bird += jml_bird
```
- **Baris 101 (`for kode_model, file_weight, label_tampil in DAFTAR_MODEL:`)**:
  - **Outer loop** dengan **tuple unpacking**: setiap elemen tuple 3-isi pada `DAFTAR_MODEL` langsung dipecah ke 3 variabel (`kode_model`, `file_weight`, `label_tampil`).
  - Iterasi 1: `"yolo11n"`, `"yolo11n.pt"`, `"YOLO11n (Nano)"`.
  - Iterasi 2: `"yolo11s"`, `"yolo11s.pt"`, `"YOLO11s (Small)"`.
- **Baris 102 (`model = YOLO(file_weight)`)**: Melakukan **instansiasi objek** dari class `YOLO` dengan mengirim argumen `file_weight` (`"yolo11n.pt"` atau `"yolo11s.pt"`). Di sini bobot model dimuat ke memori sekali per model (di luar loop foto, agar waktu muat model tidak membebani waktu inferensi foto).
- **Baris 103**: Mengambil **value** path folder output dari dictionary `MAP_FOLDER_MODEL` menggunakan **key** `kode_model`.
- **Baris 104–105**: Menginisialisasi akumulator `total_bird` (`int`, `0`) dan `total_ms` (`float`, `0.0`) untuk model yang sedang diuji.
- **Baris 107 (`for i, nama_file in enumerate(daftar_foto, start=1):`)**:
  - **Inner loop** menggunakan built-in function `enumerate()` dengan keyword argument `start=1`, yang menghasilkan pasangan `(nomor_urut, nama_file)` dari `1` sampai `20`.
- **Baris 108**: Menyusun alamat lengkap foto dengan `os.path.join(folder, nama_file)` (misal `"foto\\a1.jpg"`).
- **Baris 109**: Memanggil fungsi `kategori_foto` dengan argumen `nama_file`, return value-nya disimpan di variabel `kat`.
- **Baris 111 (`t0 = time.perf_counter()`)**: Mencatat stempel waktu presisi tinggi (dalam detik, tipe `float`) tepat sebelum inferensi dimulai.
- **Baris 112 (`results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)`)**:
  - Memanggil method `.predict()` pada objek `model` dengan 4 **keyword arguments**:
    - `source=path_foto`: path gambar input.
    - `conf=conf`: threshold confidence (`0.20`).
    - `save=False`: menonaktifkan penyimpanan otomatis ke folder default Ultralytics (`runs/detect`).
    - `verbose=False`: menonaktifkan cetakan log detail bawaan Ultralytics di terminal.
  - Tidak diberi argumen `classes=...`, sehingga model mendeteksi seluruh 80 kelas COCO secara terbuka pada gambar.
  - Return value-nya disimpan ke `results` (berupa `list` berisi 1 objek hasil untuk 1 gambar input, yaitu `results[0]`).
- **Baris 113 (`waktu_ms = (time.perf_counter() - t0) * 1000`)**: Menghitung selisih waktu selesai dikurangi waktu mulai `t0` (detik), lalu dikali `1000` untuk konversi ke **milidetik (ms)**.
- **Baris 114 (`total_ms += waktu_ms`)**: **Augmented assignment** (`total_ms = total_ms + waktu_ms`) untuk mengakumulasi total durasi inferensi.
- **Baris 116–117**: Jika `simpan` bernilai `True`, memanggil method `.save()` pada `results[0]` (index ke-0 dari list `results`) dengan keyword argument `filename=...` agar gambar hasil deteksi ber-bounding box tersimpan ke `hasil_foto/<kode_model>/<nama_file>`.
- **Baris 119 (`bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]`)**:
  - Mengakses atribut `results[0].boxes` yang berisi seluruh objek kotak deteksi (*bounding box*) pada foto tersebut.
  - Untuk setiap kotak `b`:
    - `b.cls[0]` adalah tensor ID kelas COCO (elemen index `0`); dikonversi ke bilangan bulat dengan **type casting** `int(...)`, lalu dibandingkan `== 14` (ID kelas **`bird`** pada COCO). Objek non-burung (seperti `book` dari kertas NIM) otomatis tersaring keluar!
    - `b.conf[0]` adalah tensor skor confidence; dikonversi ke bilangan desimal dengan **type casting** `float(...)` dan dimasukkan ke list `bird_confs`.
- **Baris 120 (`jml_bird = len(bird_confs)`)**: Menghitung jumlah burung terdeteksi menggunakan `len()`.
- **Baris 121 (`avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0`)**: Ternary expression untuk menghitung rata-rata confidence burung di foto tersebut, atau `0.0` jika `jml_bird == 0`.
- **Baris 122 (`total_bird += jml_bird`)**: Menambahkan jumlah burung foto ini ke akumulator `total_bird`.

#### 5C. Menyimpan Record ke List & Mencetak Progres (Baris 124–136)
```python
            data_hasil.append({
                "Nama File": nama_file,
                "Kategori": kat,
                "Model": kode_model,
                "Jumlah Bird": jml_bird,
                "Rata-rata Confidence": round(avg_conf, 2) if jml_bird > 0 else 0.0,
                "Waktu (ms)": round(waktu_ms, 1),
            })

            print(
                f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> "
                f"{jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms"
            )
```
- **Baris 124–131**: Memanggil method `.append()` pada list `data_hasil` dengan argumen sebuah **dictionary** baru yang memiliki 6 pasangan **key–value** (`"Nama File"`, `"Kategori"`, `"Model"`, `"Jumlah Bird"`, `"Rata-rata Confidence"`, `"Waktu (ms)"`). Fungsi `round(angka, n)` membulatkan `float` hingga `n` angka di belakang koma.
- **Baris 133–136**: Mencetak log progres tiap foto ke terminal. Format specifier `:.2f` dan `:.1f` di dalam f-string memformat float agar selalu tampil 2 atau 1 angka desimal.

#### 5D. Rekap Per Model, Cetak Ringkasan Terminal, & Auto-Export (Baris 138–169)
```python
        rekap = hitung_rekap_kondisi(data_hasil, kode_model)
        rata_ms = total_ms / len(daftar_foto)
        rekap_akhir.append((label_tampil, rekap, rata_ms))

        ringkasan_model.append({
            "Model": kode_model,
            "Total Bird": total_bird,
            "Rata-rata Conf Keseluruhan": round(rekap["all"][0], 2),
            "Rata-rata Conf Dalam Sangkar": round(rekap["dalam"][0], 2),
            "Rata-rata Conf Luar Sangkar": round(rekap["luar"][0], 2),
            "Rata-rata Waktu (ms/foto)": round(rata_ms, 1),
        })

        tulis_log(
            f"SELESAI {kode_model} | Total bird: {total_bird} | "
            f"avg conf: {rekap['all'][0]:.2f} | {rata_ms:.1f} ms/foto"
        )

    print("\n" + "=" * 68)
    print(f"RINGKASAN PERBANDINGAN YOLO11n vs YOLO11s (NIM: {NIM} | Conf >= {conf})")
    print("=" * 68)
    for judul, rkp, ms in rekap_akhir:
        print(f"[{judul}]")
        print(f"  - Rata-rata Confidence Keseluruhan : {rkp['all'][0]:.2f}  ({rkp['all'][1]}/{rkp['all'][2]} foto terdeteksi)")
        print(f"  - Rata-rata Dalam Sangkar          : {rkp['dalam'][0]:.2f}  ({rkp['dalam'][1]}/{rkp['dalam'][2]} foto terdeteksi)")
        print(f"  - Rata-rata Di Luar Sangkar        : {rkp['luar'][0]:.2f}  ({rkp['luar'][1]}/{rkp['luar'][2]} foto terdeteksi)")
        print(f"  - Rata-rata Waktu Proses           : {ms:.1f} ms/foto")
    print("=" * 68)

    simpan_csv(data_hasil, FILE_CSV)
    simpan_excel(data_hasil, ringkasan_model, FILE_EXCEL)
    print(f"Hasil tersimpan di {FOLDER_HASIL}/ (yolo11n & yolo11s), {FILE_CSV}, dan {FILE_EXCEL}\n")
```
- **Baris 138**: Setelah inner loop selesai untuk 1 model, memanggil `hitung_rekap_kondisi` dengan 2 argumen (`data_hasil`, `kode_model`) dan menyimpan dictionary hasilnya ke variabel `rekap`.
- **Baris 139**: Menghitung rata-rata waktu inferensi per foto (`total_ms` dibagi jumlah foto).
- **Baris 140**: Menambahkan sebuah **tuple** `(label_tampil, rekap, rata_ms)` ke list `rekap_akhir`.
- **Baris 142–149**: Menambahkan **dictionary** ringkasan model ini ke list `ringkasan_model` (untuk Sheet 2 Excel). Perhatikan cara akses bertingkat `rekap["all"][0]`:
  - `rekap["all"]` mengakses **key** `"all"` dari dictionary `rekap` (hasilnya tuple `(avg, terdeteksi, total)`).
  - `[0]` mengambil elemen **index ke-0** dari tuple tersebut (yaitu nilai rata-rata `avg`).
- **Baris 151–154**: Mencatat ringkasan selesai model ini ke `riwayat_log.txt` via `tulis_log(...)`.
- **Baris 156–165**: Setelah outer loop selesai memproses kedua model (`YOLO11n` dan `YOLO11s`):
  - `"=" * 68` adalah **string repetition** (mengulang karakter `"="` sebanyak 68 kali sebagai garis pemisah).
  - `for judul, rkp, ms in rekap_akhir:` melakukan tuple unpacking untuk mencetak ringkasan tiap model.
  - `rkp['all'][0]` = rata-rata confidence, `rkp['all'][1]` = jumlah foto terdeteksi, `rkp['all'][2]` = total foto. Pola yang sama digunakan untuk key `'dalam'` dan `'luar'`.
- **Baris 167**: Memanggil `simpan_csv` dengan argumen `data_hasil` dan `FILE_CSV`.
- **Baris 168**: Memanggil `simpan_excel` dengan argumen `data_hasil`, `ringkasan_model`, dan `FILE_EXCEL`.
- **Baris 169**: Mencetak informasi akhir lokasi semua file output ke terminal.

---

### Bagian 6 — Entry Point Program (Baris 172–174)

```python
# 6. Entry Point Program
if __name__ == "__main__":
    jalankan_deteksi()
```

- **Baris 173 (`if __name__ == "__main__":`)**:
  - `__name__` adalah **dunder variable** (*double underscore variable*) bawaan Python.
  - Jika file `deteksi.py` dijalankan langsung dari terminal (`python deteksi.py`), Python memberi nilai `"__main__"` pada `__name__`, sehingga kondisi ini bernilai `True`.
  - Jika suatu saat `deteksi.py` di-import sebagai modul oleh file Python lain (`import deteksi`), nilai `__name__` menjadi `"deteksi"` (bukan `"__main__"`), sehingga fungsi tidak otomatis berjalan sendiri.
- **Baris 174 (`jalankan_deteksi()`)**: Memanggil fungsi utama tanpa mengirim argumen, sehingga ketiganya otomatis menggunakan **default parameter** (`folder="foto"`, `conf=0.20`, `simpan=True`).

---

## Ringkasan 1 Menit (Siap Pakai Saat Presentasi)

> *"Skrip `deteksi.py` saya susun modular dalam 6 bagian. Di bagian awal, program mencetak konstanta `NIM` dan stempel waktu otomatis `WAKTU_MULAI`, lalu mendefinisikan konfigurasi folder, `CONF_THRESHOLD = 0.20`, list tuple `DAFTAR_MODEL` (`yolo11n.pt` dan `yolo11s.pt`), serta dictionary `MAP_FOLDER_MODEL` yang memetakan key nama model ke value folder output-nya. Pada fungsi utama `jalankan_deteksi()`, saya menggunakan nested loop: outer loop mengiterasi dua model YOLO dengan instansiasi `YOLO(file_weight)`, sedangkan inner loop mengiterasi 20 foto uji, mengategorikannya dengan `kategori_foto()`, menjalankan `model.predict()` dengan keyword arguments `conf=0.20`, dan mengukur waktu inferensi murni memakai `time.perf_counter()`. Meski gambar anotasi menampilkan semua objek, pada baris list comprehension saya memfilter khusus kelas COCO `14` (`bird`) agar objek selain burung seperti kertas NIM tidak ikut terhitung ke statistik. Di akhir, `hitung_rekap_kondisi()` menghitung rata-rata confidence keseluruhan, dalam sangkar, dan luar sangkar khusus foto yang terdeteksi, mencetak ringkasan ke terminal, menulis log ke `riwayat_log.txt`, dan mengekspornya ke CSV serta Excel 2 sheet menggunakan `pandas` dan `openpyxl`."*
