# Panduan Belajar dari 0: Penjelasan Setiap Baris `model.py`

Dokumen ini menjelaskan **`model.py` (Baris 1 sampai Baris 190)** dari nol dengan bahasa sederhana, cocok untuk pemula yang belum paham Python sama sekali.

> **Apa tugas `model.py`?**
> Bayangkan sebuah restoran: **`gui.py` adalah ruang makan (tampilan yang dilihat pengguna)**, sedangkan **`model.py` adalah dapurnya (otak pemrosesan)**. Semua pekerjaan berat seperti memuat AI YOLO, mendeteksi burung di foto, menghitung rata-rata *confidence*, menulis log, dan menyimpan file CSV/Excel terjadi di `model.py`.

---

## Kamus Dasar Python (Baca Ini Dulu Sebelum Masuk ke Baris Kode)

Agar tidak bingung saat membaca kode di bawah, pahami 8 istilah dasar ini dulu:

1. **`import`** = Meminjam alat/pustaka buatan orang lain agar kita tidak perlu bikin dari nol (contoh: `import os` untuk urusan folder/file).
2. **Variabel** (`NIM = "310124023848"`) = Wadah berlabel untuk menyimpan data. Nama berhuruf BESAR semua (seperti `NIM`, `FILE_CSV`) menandakan **konstanta** (nilai tetap).
3. **String (`"..."`) & f-string (`f"Halo {NIM}"`)** = Teks. Jika ada huruf `f` di depan tanda kutip, tanda `{...}` di dalamnya akan otomatis diganti dengan isi variabelnya.
4. **List (`[...]`)** = Daftar berurutan yang isinya bisa ditambah/diubah (contoh: `[10, 20, 30]`).
5. **Tuple (`(...)`)** = Daftar berurutan yang isinya tetap/tidak diubah-ubah (contoh: `(".jpg", ".png")`).
6. **Dictionary / Dict (`{kunci: nilai}`)** = Kumpulan pasangan **nama kunci** dan **isinya**, mirip kamus (contoh: `{"Model": "yolo11n", "Jumlah Bird": 2}`).
7. **Fungsi (`def nama_fungsi(input):`)** = Resep / paket perintah yang diberi nama supaya bisa dipanggil berulang kali. `return` artinya mengembalikan hasil dari fungsi tersebut.
8. **Loop (`for x in daftar:`) & Kondisi (`if ...:`)** = `for` artinya mengulang perintah untuk setiap isi daftar; `if` artinya menjalankan perintah hanya jika syaratnya benar.

---

## Penjelasan Baris demi Baris (`model.py`)

### Bagian 1 — Identitas Mahasiswa & Waktu Eksekusi (Baris 1–12)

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

- **Baris 1 (`from datetime import datetime`)**: Mengambil alat `datetime` dari modul bawaan Python `datetime` supaya program bisa membaca tanggal dan jam komputer saat ini.
- **Baris 3 (`# 1. Identitas...`)**: Tanda `#` adalah **komentar** (catatan untuk manusia). Komputer tidak menjalankan baris komentar.
- **Baris 4 (`NIM = "310124023848"`)**: Menyimpan NIM Anda sebagai teks ke dalam variabel `NIM`.
- **Baris 5 (`WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")`)**:
  - `datetime.now()` mengambil tanggal & jam komputer detik ini juga.
  - `.strftime(...)` (*string format time*) mengubahnya menjadi teks rapi:
    - `%d` = tanggal (2 digit), `%m` = bulan, `%Y` = tahun (4 digit)
    - `%H` = jam (00–23), `%M` = menit, `%S` = detik
  - Contoh hasil: `"28-12-2026 19:15:00"`.
- **Baris 6–7 (`print(...)`)**: Menampilkan NIM dan Waktu ke layar terminal hitam/PowerShell saat program pertama kali dibuka (sebagai bukti eksekusi tugas).
- **Baris 9 (`import os`)**: Meminjam modul `os` (*Operating System*) untuk cek folder, bikin folder, baca daftar file, dan gabung alamat folder.
- **Baris 10 (`import time`)**: Meminjam modul `time` untuk menghitung stopwatch (berapa milidetik waktu AI mendeteksi 1 foto).
- **Baris 11 (`import pandas as pd`)**: Meminjam pustaka `pandas` (disingkat `pd`) untuk membuat tabel data lalu menyimpannya menjadi file `.csv` dan `.xlsx` (Excel).
- **Baris 12 (`from ultralytics import YOLO`)**: Meminjam class `YOLO` dari pustaka `ultralytics` agar kita bisa memakai model AI **YOLO11n** dan **YOLO11s**.

---

### Bagian 2 — Konfigurasi Folder, File Output, & Daftar Model (Baris 14–30)

```python
# 2. Konfigurasi Folder, File Output, & Daftar Model
DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
FILE_CSV = "hasil_perbandingan_yolo.csv"
FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"
FILE_LOG = "riwayat_log.txt"
EKSTENSI_FOTO = (".jpg", ".jpeg", ".png", ".webp")

DAFTAR_MODEL = [
    ("yolo11n", "yolo11n.pt", "YOLO11n (Nano)"),
    ("yolo11s", "yolo11s.pt", "YOLO11s (Small)"),
]

MAP_FOLDER_MODEL = {
    "yolo11n": os.path.join(FOLDER_HASIL, "yolo11n"),
    "yolo11s": os.path.join(FOLDER_HASIL, "yolo11s"),
}
```

- **Baris 15 (`DEFAULT_FOLDER_FOTO = "foto"`)**: Nama folder bawaan tempat menyimpan 20 foto uji.
- **Baris 16 (`FOLDER_HASIL = "hasil_foto"`)**: Nama folder induk tempat menyimpan foto hasil deteksi yang sudah diberi kotak (*bounding box*).
- **Baris 17 (`FILE_CSV = "hasil_perbandingan_yolo.csv"`)**: Nama file output berformat CSV (teks dipisah koma).
- **Baris 18 (`FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"`)**: Nama file output berformat Excel.
- **Baris 19 (`FILE_LOG = "riwayat_log.txt"`)**: Nama file teks catatan riwayat jalannya program.
- **Baris 20 (`EKSTENSI_FOTO = (".jpg", ".jpeg", ".png", ".webp")`)**: Daftar akhiran file gambar yang boleh dibaca program (supaya file selain gambar seperti `.txt` tidak ikut diproses).
- **Baris 22–25 (`DAFTAR_MODEL = [...]`)**: Daftar 2 model yang dibandingkan. Setiap model berisi 3 informasi dalam tanda kurung (tuple):
  1. Kode singkat model (`"yolo11n"` / `"yolo11s"`) — dipakai di tabel & nama folder.
  2. Nama file bobot AI (`"yolo11n.pt"` / `"yolo11s.pt"`) — file otak AI yang sudah dilatih (*pretrained*).
  3. Nama label yang enak dibaca manusia (`"YOLO11n (Nano)"` / `"YOLO11s (Small)"`).
- **Baris 27–30 (`MAP_FOLDER_MODEL = {...}`)**: Kamus (dictionary) yang memetakan nama model ke alamat foldernya:
  - `os.path.join(FOLDER_HASIL, "yolo11n")` otomatis menggabungkan menjadi `"hasil_foto\\yolo11n"` di Windows (atau `"hasil_foto/yolo11n"` di Mac/Linux) supaya tidak salah tanda garis miring.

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
- **Baris 34**: Membuat fungsi bernama `tulis_log` yang menerima 1 input teks bernama `pesan`.
- **Baris 35**: Mengambil waktu sekarang dengan format `Tahun-Bulan-Tanggal Jam:Menit:Detik`.
- **Baris 36**: Menyusun satu baris teks log, misalnya `"[2026-12-28 19:15:02] MULAI EKSEKUSI...\n"`. Tanda `\n` artinya **Enter / pindah baris baru**.
- **Baris 37 (`with open(FILE_LOG, "a", encoding="utf-8") as f:`)**:
  - Membuka file `riwayat_log.txt`.
  - `"a"` (*append*) artinya **tambahkan di bagian bawah**, bukan menghapus isi log lama!
  - `encoding="utf-8"` supaya semua huruf/simbol tersimpan tanpa rusak.
  - `with ... as f:` artinya otomatis menutup file lagi setelah selesai menulis.
- **Baris 38 (`f.write(baris)`)**: Menuliskan teks `baris` ke dalam file `riwayat_log.txt`.
- **Baris 39 (`print(baris, end="")`)**: Sekaligus menampilkan baris log itu ke terminal. `end=""` dipakai agar `print` tidak menambah Enter kedua (karena `baris` sudah punya `\n`).

#### 3B. Fungsi `kategori_foto` (Baris 42–45)
```python
def kategori_foto(nama_file):
    if nama_file.lower().startswith("a"):
        return "Luar Sangkar"
    return "Dalam Sangkar"
```
- **Baris 42**: Membuat fungsi untuk menentukan apakah sebuah foto termasuk kategori **Luar Sangkar** atau **Dalam Sangkar** berdasarkan nama filenya.
- **Baris 43 (`if nama_file.lower().startswith("a"):`)**:
  - `.lower()` mengubah semua huruf menjadi huruf kecil dulu (jadi `"A1.jpg"` berubah jadi `"a1.jpg"`).
  - `.startswith("a")` mengecek apakah huruf paling depannya adalah `"a"`.
- **Baris 44**: Jika iya (misal `a1.jpg` sampai `a7.jpg`), fungsi langsung mengembalikan `"Luar Sangkar"`.
- **Baris 45**: Jika tidak (misal `s1.jpg` atau `310124023848_bukti_1.jpeg`), fungsi mengembalikan `"Dalam Sangkar"`.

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
- **Baris 48**: Menerima seluruh tabel hasil (`data_hasil`) dan nama model (`"yolo11n"` atau `"yolo11s"`).
- **Baris 49**: Cara singkat Python (*list comprehension*) untuk menyaring: *"Ambil semua baris `r` di dalam `data_hasil` yang kolom `"Model"`-nya sama dengan `nama_model`"*.
- **Baris 51 (`def rata_terdeteksi(subset):`)**: Fungsi pembantu kecil khusus di dalam sini untuk menghitung rata-rata dari sekumpulan foto (`subset`).
- **Baris 52**: Menyaring hanya angka `"Rata-rata Confidence"` dari foto yang **berhasil mendeteksi burung** (`r["Jumlah Bird"] > 0`). Foto yang tidak mendeteksi burung (`0`) sengaja tidak diikutkan ke rata-rata confidence agar nilainya tidak anjlok oleh angka nol.
- **Baris 53 (`avg = sum(terdeteksi) / len(terdeteksi) if terdeteksi else 0.0`)**:
  - `sum(terdeteksi)` = jumlahkan semua nilai confidence.
  - `len(terdeteksi)` = banyaknya foto yang terdeteksi.
  - `if terdeteksi else 0.0` = jika ada minimal 1 foto terdeteksi, hitung rata-ratanya; jika tidak ada sama sekali (kosong), hasilnya `0.0` (supaya tidak error dibagi nol!).
- **Baris 54**: Mengembalikan 3 angka sekaligus: `(rata_rata, jumlah_foto_terdeteksi, total_foto_di_kelompok_itu)`.
- **Baris 56–57**: Memisahkan `baris_model` menjadi dua kelompok: daftar foto `"Dalam Sangkar"` dan daftar foto `"Luar Sangkar"`.
- **Baris 59–63**: Mengembalikan dictionary berisi 3 hasil rekap: `"all"` (semua 20 foto), `"dalam"` (13 foto dalam sangkar), dan `"luar"` (7 foto luar sangkar).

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

- **Baris 67 (`def simpan_csv(data_hasil, path_csv=FILE_CSV):`)**: Fungsi untuk menyimpan data ke CSV. `path_csv=FILE_CSV` artinya jika pemanggil tidak menyebut nama file, otomatis dipakai `"hasil_perbandingan_yolo.csv"`.
- **Baris 68**:
  - `pd.DataFrame(data_hasil)` mengubah list dictionary Python menjadi bentuk tabel (baris & kolom).
  - `.to_csv(..., index=False, encoding="utf-8")` menyimpannya ke file `.csv`. `index=False` supaya tidak ada kolom nomor urut tambahan `0, 1, 2...` di sebelah kiri.
- **Baris 69**: Mencatat ke `riwayat_log.txt` bahwa CSV berhasil disimpan.
- **Baris 72 (`def simpan_excel(...)`)**: Fungsi untuk menyimpan file Excel `.xlsx` dengan 2 lembar (*sheet*).
- **Baris 73 (`with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:`)**: Membuka penulis file Excel menggunakan mesin pustaka `openpyxl`.
- **Baris 74**: Menulis data per foto ke sheet ke-1 bernama `"Detail per Foto"`.
- **Baris 75**: Menulis data ringkasan perbandingan model ke sheet ke-2 bernama `"Ringkasan Model"`.
- **Baris 76**: Mencatat ke log bahwa Excel berhasil disimpan.

---

### Bagian 5 — Proses Utama Deteksi & Perbandingan Model (Baris 80–190)

#### 5A. Definisi Fungsi & Validasi Awal (Baris 80–97)
```python
def jalankan_perbandingan(folder, conf, simpan=True, on_status=None, on_baris=None, on_model_selesai=None):
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Folder '{folder}' tidak ditemukan.")

    daftar_foto = sorted([f for f in os.listdir(folder) if f.lower().endswith(EKSTENSI_FOTO)])
    if not daftar_foto:
        raise ValueError("Tidak ada file gambar di folder tersebut.")

    if simpan:
        for dir_simpan in MAP_FOLDER_MODEL.values():
            os.makedirs(dir_simpan, exist_ok=True)

    data_hasil = []
    ringkasan_model = []
    rekap_akhir = []
    total_langkah = len(daftar_foto) * len(DAFTAR_MODEL)
    langkah = 0

    tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")
```
- **Baris 80**: Fungsi utama yang dipanggil oleh `gui.py`. Parameternya:
  - `folder`: alamat folder foto uji (misal `"foto"`).
  - `conf`: nilai *confidence threshold* dari slider (misal `0.20`).
  - `simpan=True`: apakah foto beranotasi perlu disimpan ke disk.
  - `on_status`, `on_baris`, `on_model_selesai`: **callback** — yaitu "saluran telepon" dari `model.py` ke `gui.py` agar `model.py` bisa melapor *"eh GUI, aku lagi proses foto ke-5 nih, tambahin baris ini ke tabel ya!"*. Default-nya `None` (boleh kosong jika dipanggil tanpa GUI).
- **Baris 81–82**: Mengecek apakah `folder` benar-benar ada (`os.path.isdir`). Jika tidak ada, lemparkan error `FileNotFoundError` agar langsung ditangkap dan ditampilkan di kotak popup GUI.
- **Baris 84**:
  - `os.listdir(folder)` mengambil semua nama file di dalam folder.
  - `if f.lower().endswith(EKSTENSI_FOTO)` hanya mengambil file gambar (`.jpg`, `.jpeg`, `.png`, `.webp`).
  - `sorted(...)` mengurutkannya sesuai abjad A–Z (`310124023848_bukti_1.jpeg`, ..., `a1.jpg`, ..., `s9.jpg`).
- **Baris 85–86**: Jika tidak ada foto sama sekali (`not daftar_foto`), lemparkan error `ValueError`.
- **Baris 88–90**: Jika checkbox `simpan` aktif, buat folder `hasil_foto/yolo11n` dan `hasil_foto/yolo11s`. `exist_ok=True` artinya *"kalau foldernya sudah ada, jangan error, lanjutkan saja"*.
- **Baris 92–94**: Menyiapkan 3 list kosong untuk menampung hasil: `data_hasil` (semua baris foto), `ringkasan_model` (ringkasan untuk Excel), `rekap_akhir` (ringkasan untuk print terminal).
- **Baris 95–96**:
  - `total_langkah = len(daftar_foto) * len(DAFTAR_MODEL)` → jika 20 foto × 2 model = `40` langkah total (dipakai menghitung persentase progress bar `0%` sampai `100%`).
  - `langkah = 0` → penghitung progres yang dimulai dari 0.
- **Baris 98**: Menulis catatan `MULAI EKSEKUSI` ke `riwayat_log.txt`.

#### 5B. Loop Model (YOLO11n lalu YOLO11s) & Loop Foto (Baris 100–151)
```python
    for kode_model, file_weight, label_tampil in DAFTAR_MODEL:
        if on_status:
            on_status(f"Memuat & menjalankan {label_tampil}...")
        model = YOLO(file_weight)
        dir_simpan = MAP_FOLDER_MODEL[kode_model]

        total_bird = 0
        total_ms = 0.0

        for i, nama_file in enumerate(daftar_foto, start=1):
            if on_status:
                on_status(f"{label_tampil} ({i}/{len(daftar_foto)}): {nama_file}")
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
- **Baris 100**: Perulangan luar untuk menjalankan model satu per satu: putaran pertama `("yolo11n", "yolo11n.pt", "YOLO11n (Nano)")`, putaran kedua `("yolo11s", "yolo11s.pt", "YOLO11s (Small)")`.
- **Baris 101–102**: Jika `on_status` diberikan oleh GUI, kirim teks status ke GUI.
- **Baris 103 (`model = YOLO(file_weight)`)**: **Baris inti AI!** Memuat file otak AI (`yolo11n.pt` atau `yolo11s.pt`) ke memori komputer.
- **Baris 104**: Mengambil alamat folder simpan milik model ini (misal `hasil_foto/yolo11n`).
- **Baris 106–107**: Menyiapkan penghitung `total_bird` (total burung terdeteksi oleh model ini) dan `total_ms` (total waktu inferensi model ini).
- **Baris 109 (`for i, nama_file in enumerate(daftar_foto, start=1):`)**: Perulangan dalam untuk memproses setiap foto satu per satu. `enumerate(..., start=1)` memberi nomor urut `i` mulai dari 1, 2, 3, ..., 20.
- **Baris 110–111**: Mengabarkan ke GUI sedang memproses foto nomor berapa (misal `"YOLO11n (Nano) (3/20): a1.jpg"`).
- **Baris 112**: Menggabungkan folder dan nama file menjadi alamat lengkap, misal `"foto\\a1.jpg"`.
- **Baris 113**: Menentukan kategori foto (`"Luar Sangkar"` atau `"Dalam Sangkar"`).
- **Baris 115 (`t0 = time.perf_counter()`)**: Menekan tombol **START** stopwatch presisi tinggi tepat sebelum AI mulai berpikir.
- **Baris 116 (`results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)`)**: **Baris inti deteksi!**
  - `source=path_foto`: foto yang dideteksi.
  - `conf=conf`: hanya ambil deteksi yang keyakinannya ≥ nilai slider (misal `0.20`).
  - `save=False`: jangan simpan otomatis ke folder default Ultralytics (`runs/detect`), karena kita mau simpan ke folder rapi kita sendiri.
  - `verbose=False`: matikan teks panjang bawaan Ultralytics di terminal.
  - Tanpa parameter `classes=...`, sehingga semua objek yang dilihat AI (termasuk kertas NIM / `book`, kursi, dll.) tetap digambar apa adanya di gambar hasil.
- **Baris 117 (`waktu_ms = (time.perf_counter() - t0) * 1000`)**: Menekan tombol **STOP** stopwatch, menghitung selisih detiknya lalu dikali `1000` agar menjadi **milidetik (ms)**.
- **Baris 118 (`total_ms += waktu_ms`)**: Menambahkan waktu foto ini ke total waktu model (`+=` artinya `total_ms = total_ms + waktu_ms`).
- **Baris 120–121 (`results[0].save(...)`)**: Jika checkbox simpan aktif, simpan gambar yang sudah digambari kotak deteksi & label oleh YOLO ke `hasil_foto/<model>/<nama_file>`.
- **Baris 123 (`bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]`)**: **Baris inti filter statistik burung!**
  - `results[0].boxes` = daftar semua kotak objek yang ditemukan YOLO di foto tersebut.
  - `int(b.cls[0]) == 14` = cek ID kelas COCO tiap kotak; **14 adalah ID kelas `bird` (burung)**. Jadi objek lain seperti `book` (kertas NIM) atau `chair` **tidak ikut dihitung**!
  - `float(b.conf[0])` = ambil skor keyakinannya sebagai angka desimal (contoh `0.83`).
- **Baris 124 (`jml_bird = len(bird_confs)`)**: Menghitung ada berapa burung yang terdeteksi di foto ini.
- **Baris 125**: Menghitung rata-rata confidence burung di foto ini (atau `0.0` jika `jml_bird == 0`).
- **Baris 126**: Menambahkan `jml_bird` ke `total_bird` model.

#### 5C. Menyimpan Data Per Foto & Mengirim ke GUI (Baris 128–152)
```python
            data_hasil.append({
                "Nama File": nama_file,
                "Kategori": kat,
                "Model": kode_model,
                "Jumlah Bird": jml_bird,
                "Rata-rata Confidence": round(avg_conf, 2) if jml_bird > 0 else 0.0,
                "Waktu (ms)": round(waktu_ms, 1),
            })

            langkah += 1
            baris_ui = (
                nama_file,
                kat,
                kode_model,
                jml_bird,
                f"{avg_conf:.2f}" if jml_bird > 0 else "-",
                f"{waktu_ms:.1f}",
            )
            if on_baris:
                on_baris(baris_ui, langkah / total_langkah)

            print(
                f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> "
                f"{jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms"
            )
```
- **Baris 128–135**: Memasukkan 1 baris data lengkap (dalam bentuk dictionary) ke list `data_hasil`. `round(avg_conf, 2)` membulatkan ke 2 angka di belakang koma; `round(waktu_ms, 1)` membulatkan ke 1 angka di belakang koma.
- **Baris 137**: Menambah hitungan progres `langkah` sebanyak 1.
- **Baris 138–145**: Menyiapkan tuple 6 kolom untuk ditampilkan di tabel GUI. Jika tidak ada burung terdeteksi, kolom confidence ditampilkan tanda `"-"` agar rapi.
- **Baris 146–147**: Memanggil callback `on_baris` untuk menambahkan baris ke tabel GUI dan memajukan progress bar (`langkah / total_langkah` menghasilkan angka desimal `0.0` sampai `1.0`).
- **Baris 149–152**: Mencetak progres foto ini ke terminal.

#### 5D. Rekap Per Model, Print Terminal, & Auto-Export (Baris 154–190)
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

        if on_model_selesai:
            on_model_selesai(kode_model, total_bird, rekap, rata_ms)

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

    return data_hasil, ringkasan_model
```
- **Baris 154**: Setelah semua 20 foto selesai diproses oleh 1 model, hitung statistik rekapnya (`all`, `dalam`, `luar`).
- **Baris 155**: Menghitung rata-rata waktu inferensi per foto (`total_ms / 20`).
- **Baris 156**: Menyimpan hasilnya ke `rekap_akhir` agar nanti bisa dicetak berbarengan di akhir terminal.
- **Baris 158–165**: Menyimpan ringkasan model ini ke `ringkasan_model` (yang nanti menjadi Sheet 2 di Excel). `rekap["all"][0]` adalah indeks ke-0 dari tuple `(avg, det, tot)` yaitu nilai rata-ratanya.
- **Baris 167–168**: Melapor ke GUI lewat `on_model_selesai` agar kartu statistik hijau (`YOLO11n`) atau biru (`YOLO11s`) langsung terisi angkanya.
- **Baris 170–173**: Mencatat status selesai model ini ke `riwayat_log.txt`.
- **Baris 175–184**: Setelah **kedua** model selesai, cetak tabel ringkasan rapi ke terminal lengkap dengan garis pemisah `"=" * 68` (68 tanda sama dengan), rata-rata confidence keseluruhan/dalam/luar, rasio foto terdeteksi (`rkp['all'][1]/rkp['all'][2]`), dan rata-rata ms/foto.
- **Baris 186–188**: Secara otomatis menyimpan `hasil_perbandingan_yolo.csv` dan `hasil_perbandingan_yolo.xlsx`, lalu mencetak pemberitahuan lokasi penyimpanan.
- **Baris 190 (`return data_hasil, ringkasan_model`)**: Mengembalikan kedua data tersebut ke `gui.py` agar `gui.py` bisa memakainya jika pengguna nanti menekan tombol Export CSV/Excel manual atau membuka Galeri.

---

## Ringkasan 1 Menit (Untuk Presentasi ke Dosen)

> *"File `model.py` adalah bagian backend pemrosesan AI. Di paling atas, ia mencetak NIM dan waktu eksekusi otomatis. Kemudian fungsi utama `jalankan_perbandingan()` membaca seluruh foto uji, mengategorikannya otomatis (`a*` = Luar Sangkar, lainnya = Dalam Sangkar), lalu menjalankan model `yolo11n.pt` dan `yolo11s.pt` dengan `model.predict(..., conf=conf)` sambil mengukur waktu inferensi murni memakai `time.perf_counter()`. Meski gambar anotasi menampilkan semua objek, statistik hanya menghitung kelas COCO `14` (`bird`) agar benda lain seperti kertas NIM tidak ikut terhitung. Di akhir, `model.py` mencetak rekap ke terminal, mencatat ke `riwayat_log.txt`, dan otomatis mengekspor ke CSV dan Excel 2 sheet."*
