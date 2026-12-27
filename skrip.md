# Penjelasan Lengkap & Mendalam Kode `deteksi.py`

Dokumen ini menjelaskan **setiap bagian, blok kode, parameter penting, serta konsep teknis** pada file `deteksi.py` untuk tugas **Computer Vision — Studi Kasus 19 (Deteksi Burung di Dalam Sangkar, NIM: 310124023848)** dengan perbandingan model **YOLO11n** vs **YOLO11s** dan antarmuka **CustomTkinter (Light Mode)**.

---

## 1. Gambaran Besar Arsitektur Program

Program ini menggunakan pola **GUI Desktop + Background Worker Thread**:
- **Main Thread (UI Thread)**: Menjalankan `root.mainloop()` milik CustomTkinter untuk merender jendela, menerima klik tombol, menggeser slider, dan menampilkan tabel/gambar.
- **Worker Thread (`threading.Thread`)**: Menjalankan proses berat (memuat model `YOLO11n` dan `YOLO11s`, melakukan inferensi gambar satu per satu, menyimpan gambar hasil, dan mengekspor CSV/Excel).
- **Komunikasi antar Thread (`self.root.after(0, ...)`)**: Setiap kali worker thread selesai memproses 1 foto, pembaruan tampilan (tambah baris tabel, geser progress bar, ubah teks status) dikirim ke main thread agar aman (*thread-safe*) dan GUI tidak *crash* atau *freeze*.

```text
Start Program
  ├─> Cetak NIM & Waktu otomatis di terminal (baris 1–6)
  ├─> Import library & definisi konstanta/fungsi bantu (baris 8–65)
  ├─> Buka GUI CustomTkinter Light Mode (AplikasiDeteksiBurung)
  ├─> User pilih folder dataset, atur Confidence Threshold, klik "Jalankan Perbandingan"
  ├─> mulai_thread() -> jalankan_deteksi() di thread latar belakang
  │     ├─> Validasi folder & ambil daftar file foto (.jpg/.jpeg/.png/.webp)
  │     ├─> Loop Model 1: yolo11n.pt -> prediksi kelas 14 (bird) pada semua foto
  │     └─> Loop Model 2: yolo11s.pt -> prediksi kelas 14 (bird) pada semua foto
  │           ├─> Simpan gambar beranotasi via results[0].save(...)
  │           ├─> Hitung jumlah bird, rata-rata confidence, dan waktu inferensi (ms)
  │           ├─> Update tabel, progress bar, & kartu statistik via root.after(0, ...)
  │           └─> Catat aktivitas ke riwayat_log.txt
  ├─> Cetak rekap perbandingan di terminal (keseluruhan, dalam sangkar, luar sangkar, ms/foto)
  ├─> Auto-export ke hasil_perbandingan_yolo.csv & hasil_perbandingan_yolo.xlsx
  └─> User bisa melihat Preview 1 foto, Galeri Full YOLO11n / Full YOLO11s (+ Zoom), atau Export manual
```

---

## 2. Penjelasan Detail Bagian per Bagian

### Bagian 1 — Identitas NIM & Waktu Eksekusi (Baris 1–6)

```python
from datetime import datetime

NIM = "310124023848"
WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
print("NIM  :", NIM)
print("Waktu:", WAKTU_MULAI)
```

- **Mengapa diletakkan paling atas?** Agar identitas mahasiswa (`NIM`) dan waktu mulai program (`WAKTU_MULAI`) langsung tercetak di terminal begitu skrip dieksekusi, bahkan sebelum library besar seperti `ultralytics` selesai dimuat atau jendela GUI muncul.
- `datetime.now()` mengambil waktu sistem saat ini, lalu `.strftime("%d-%m-%Y %H:%M:%S")` memformatnya menjadi `Tanggal-Bulan-Tahun Jam:Menit:Detik` (contoh: `27-12-2026 15:08:45`).
- Variabel `NIM` dan `WAKTU_MULAI` juga dipakai ulang di judul window, header GUI, badge waktu, log, dan ringkasan terminal.

---

### Bagian 2 — Import Library (Baris 8–15)

```python
import os
import time
import threading
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
import pandas as pd
from PIL import Image
from ultralytics import YOLO
```

| Library | Peran & Kegunaan Spesifik di Kode |
| :--- | :--- |
| `os` | Mengecek folder (`os.path.isdir`), mengecek file (`os.path.exists`), membaca isi folder (`os.listdir`), menggabungkan path lintas OS (`os.path.join`), dan membuat folder output (`os.makedirs(..., exist_ok=True)`). |
| `time` | Mengukur waktu inferensi per foto menggunakan `time.perf_counter()` yang memiliki presisi tinggi hingga sub-milidetik. |
| `threading` | Membuat thread latar belakang (`threading.Thread`) agar proses deteksi AI tidak membekukan GUI. |
| `ttk` | Menyediakan widget tabel `ttk.Treeview` dan `ttk.Style` karena CustomTkinter belum memiliki widget tabel bawaan. |
| `filedialog` | Menampilkan dialog sistem operasi untuk memilih folder (`askdirectory`) dan memilih lokasi simpan file (`asksaveasfilename`). |
| `messagebox` | Menampilkan popup notifikasi standar OS (`showinfo`, `showwarning`, `showerror`). |
| `customtkinter as ctk` | Framework GUI modern berbasis Tkinter untuk membuat tampilan Light Mode dengan sudut membulat (*rounded corners*), `CTkSlider`, `CTkProgressBar`, `CTkScrollableFrame`, dan `CTkImage` tajam di layar High-DPI. |
| `pandas as pd` | Mengubah struktur list of dict (`self.data_hasil` dan `self.ringkasan_model`) menjadi tabel `DataFrame`, lalu mengekspornya ke CSV (`to_csv`) dan Excel multi-sheet (`ExcelWriter` + `to_excel`). |
| `PIL.Image` | Membuka file gambar hasil deteksi (`Image.open`) dan mengecilkan resolusi gambar secara proporsional (`img.thumbnail`) untuk ditampilkan pada Preview, Galeri, dan Zoom. |
| `ultralytics.YOLO` | Memuat arsitektur & bobot model `yolo11n.pt` dan `yolo11s.pt`, menjalankan prediksi objek (`model.predict`), serta menyimpan gambar beranotasi bounding box (`results[0].save`). |

---

### Bagian 3 — Konstanta & Konfigurasi Global (Baris 17–32)

```python
DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
FILE_CSV = "hasil_perbandingan_yolo.csv"
FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"
FILE_LOG = "riwayat_log.txt"
KELAS_BIRD_COCO = 14

DAFTAR_MODEL = [
    ("yolo11n", "yolo11n.pt", "YOLO11n (Nano)"),
    ("yolo11s", "yolo11s.pt", "YOLO11s (Small)"),
]

MAP_FOLDER_MODEL = {
    "yolo11n": os.path.join(FOLDER_HASIL, "yolo11n"),
    "yolo11s": os.path.join(FOLDER_HASIL, "yolo11s"),
}
```

- **Keuntungan menaruh konfigurasi di konstanta global**: Jika suatu saat nama folder/file atau daftar model ingin diubah, cukup ubah di satu tempat ini tanpa mencari-cari di seluruh kode.
- `KELAS_BIRD_COCO = 14`: Pada dataset standar COCO (80 kelas), indeks `0` = person, ..., indeks `14` = **bird**. Filter ini membuat model hanya mendeteksi burung dan mengabaikan objek lain di sekitar sangkar.
- `DAFTAR_MODEL`: Berisi tuple `(kode_model, file_weight, label_tampil)`:
  - `kode_model` (`"yolo11n"`, `"yolo11s"`): dipakai sebagai key dictionary, isi kolom tabel, dan nama folder.
  - `file_weight` (`"yolo11n.pt"`, `"yolo11s.pt"`): nama file bobot pretrained yang dibaca `YOLO(...)`.
  - `label_tampil` (`"YOLO11n (Nano)"`, `"YOLO11s (Small)"`): teks yang ramah dibaca untuk status GUI dan ringkasan terminal.
- `MAP_FOLDER_MODEL`: Memetakan kode model ke folder hasil (`hasil_foto/yolo11n` dan `hasil_foto/yolo11s`).

---

### Bagian 4 — Fungsi-Fungsi Bantu (Baris 35–65)

#### 4.1 `tulis_log(pesan)` (Baris 35–40)
```python
def tulis_log(pesan):
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = f"[{waktu}] {pesan}\n"
    with open(FILE_LOG, "a", encoding="utf-8") as f:
        f.write(baris)
    print(baris, end="")
```
- Membuka `riwayat_log.txt` dengan mode `"a"` (*append*) sehingga log eksekusi lama **tidak terhapus**, melainkan terus ditambahkan di baris paling bawah.
- Menggunakan `with open(...)` agar file otomatis tertutup dengan aman meski terjadi error.
- `print(baris, end="")` sekaligus menampilkan log ke terminal (`end=""` mencegah baris kosong ganda karena `baris` sudah diakhiri `\n`).

#### 4.2 `kategori_foto(nama_file)` (Baris 43–46)
```python
def kategori_foto(nama_file):
    if nama_file.lower().startswith("a"):
        return "Luar Sangkar"
    return "Dalam Sangkar"
```
- Menentukan kategori kondisi foto secara otomatis dari nama filenya:
  - `.lower()` memastikan huruf besar (`A1.jpg`) maupun kecil (`a1.jpg`) tetap dikenali.
  - Awalan `a` → `"Luar Sangkar"` (kondisi pembanding tanpa halangan jeruji).
  - Selain awalan `a` (misalnya `310124023848_bukti_1.jpeg`) → `"Dalam Sangkar"` (kondisi utama studi kasus dengan halangan jeruji sangkar).

#### 4.3 `hitung_rekap_kondisi(data_hasil, nama_model)` (Baris 49–65)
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
- Menyaring `data_hasil` khusus untuk satu model (`baris_model`), lalu memisahkannya lagi menjadi subset `dalam` dan `luar`.
- Fungsi pembantu `rata_terdeteksi(subset)` hanya mengambil nilai confidence dari foto yang **berhasil mendeteksi burung (`Jumlah Bird > 0`)**. Tujuannya agar foto yang gagal deteksi (`0.0`) tidak merusak perhitungan rata-rata confidence deteksi, sambil tetap melaporkan rasio keberhasilan deteksi lewat `len(terdeteksi)` dibanding `len(subset)` (misalnya `15/18 foto terdeteksi`).
- Jika `terdeteksi` kosong, dikembalikan `0.0` untuk menghindari error `ZeroDivisionError`.

---

### Bagian 5 — Kelas Utama `AplikasiDeteksiBurung` (Baris 68–839)

#### 5.1 `__init__(self, root)` (Baris 69–85)
- Menyimpan referensi jendela utama (`self.root = root`), mengatur judul, ukuran default `1120x760`, batas minimal resize `960x640`, dan warna background abu-abu muda `#F3F4F6`.
- Membuat 4 variabel kontrol CustomTkinter (*observable variables*) yang otomatis tersinkronisasi dengan widget UI:
  - `self.folder_foto = ctk.StringVar(value=DEFAULT_FOLDER_FOTO)` → terhubung ke input `CTkEntry`.
  - `self.conf_var = ctk.DoubleVar(value=0.25)` → terhubung ke `CTkSlider`.
  - `self.simpan_gambar = ctk.BooleanVar(value=True)` → terhubung ke `CTkCheckBox`.
  - `self.progress_var = ctk.DoubleVar(value=0.0)` → menyimpan progres dalam skala `0–100`.
- Menginisialisasi struktur data memori:
  - `self.data_hasil = []`: list berisi dictionary hasil tiap foto untuk tiap model.
  - `self.ringkasan_model = []`: list berisi dictionary ringkasan per model (untuk sheet 2 Excel).
- Memanggil `self.siapkan_style_tabel()` dan `self.buat_antarmuka()`.

#### 5.2 `siapkan_style_tabel(self)` (Baris 87–118)
- Menggunakan `style.theme_use("clam")` karena tema bawaan Windows pada `ttk` sering mengabaikan perubahan warna background heading.
- Mengatur style kustom `"Modern.Treeview"`:
  - Isi sel: background putih `#FFFFFF`, teks gelap `#1F2937`, tinggi baris `32px`, font `Segoe UI 10`, tanpa border (`borderwidth=0`).
  - Header kolom (`Modern.Treeview.Heading`): background `#F9FAFB`, teks `#374151` bold, `relief="flat"`, padding `(10, 10)`.
  - `style.map(...)`: saat baris dipilih (`selected`), background menjadi biru muda `#DBEAFE` dengan teks biru `#1D4ED8`; saat kursor diarahkan ke heading (`active`), background sedikit menggelap ke `#F3F4F6`.

#### 5.3 `buat_antarmuka(self)` (Baris 120–406)
Menyusun seluruh tampilan secara vertikal menggunakan layout manager `pack` dan `grid`:

1. **Header Bar (Baris 121–162)**:
   - `header = ctk.CTkFrame(..., height=78)` dengan `header.pack_propagate(False)` agar tingginya terkunci tepat `78px` dan tidak menyusut/melebar mengikuti isi.
   - Kiri: Judul utama (*Bird Detection Benchmark*, `size=20, weight="bold"`) dan subjudul studi kasus + NIM (`size=12`).
   - Kanan: Badge waktu (`badge_waktu`) dengan latar biru sangat muda `#EFF6FF` dan border `#BFDBFE`.
   - Di bawah header terdapat garis pemisah tipis 1px (`height=1, fg_color="#E5E7EB"`).

2. **Container Utama & Card Kontrol (Baris 164–253)**:
   - `body` membungkus seluruh konten di bawah header dengan jarak tepi `padx=28, pady=18`.
   - `card_ctrl` adalah kartu putih dengan sudut melengkung (`corner_radius=12`) dan border tipis `#E5E7EB` berisi:
     - **Baris Folder Dataset**: Label `Folder Dataset`, kotak input `CTkEntry` yang melebar otomatis (`fill="x", expand=True`), dan tombol `Browse...` (`command=self.pilih_folder`).
     - **Baris Opsi**:
       - `CTkSlider` dari `0.10` hingga `0.90` dengan `number_of_steps=80` (sehingga tiap geseran bernilai tepat kelipatan `0.01`). Callback `command=lambda v: self.lbl_conf.configure(text=f"{float(v):.2f}")` langsung memperbarui badge angka confidence secara real-time saat slider digeser.
       - `CTkCheckBox` untuk mengaktifkan/menonaktifkan penyimpanan gambar hasil prediksi ke `hasil_foto/yolo11n` dan `hasil_foto/yolo11s`.

3. **Baris Tombol Aksi (Baris 255–345)**:
   - Terdiri dari 6 `CTkButton` sejajar horizontal (`side="left"`):
     - `self.btn_jalan` (tombol utama gelap `#111827`) → menjalankan `self.mulai_thread`.
     - `self.btn_csv` & `self.btn_excel` → export manual.
     - `self.btn_preview` → membuka preview 1 foto yang dipilih di tabel (`lambda: self.buka_preview_gambar(None)`).
     - `self.btn_galeri_n` (aksen hijau) & `self.btn_galeri_s` (aksen biru) → membuka galeri seluruh foto untuk masing-masing model (`lambda: self.buka_galeri_model("yolo11n")` / `"yolo11s"`).

4. **Status & Progress Bar (Baris 347–365)**:
   - `self.lbl_status`: menampilkan teks status seperti *"Siap dijalankan."*, *"YOLO11n (3/18): a1.jpg"*, hingga *"Selesai!"*.
   - `self.progress`: `CTkProgressBar` dengan rentang nilai `0.0` (0%) sampai `1.0` (100%), dimulai dari `self.progress.set(0.0)`.

5. **Kartu Ringkasan Statistik (Baris 367–379)**:
   - `baris_stat` memakai `grid` dengan `columnconfigure(0, weight=1)` dan `columnconfigure(1, weight=1)` agar kartu `YOLO11n` dan `YOLO11s` selalu membagi lebar jendela tepat **50% : 50%** meskipun jendela di-resize.
   - Hasil return `(lbl_val, lbl_sub)` disimpan di dictionary `self.kartu_stat["yolo11n"]` dan `self.kartu_stat["yolo11s"]` agar mudah diakses dalam loop deteksi.

6. **Tabel Hasil & Scrollbar (Baris 381–406)**:
   - Label petunjuk singkat di atas tabel.
   - `card_tabel` di-pack dengan `fill="both", expand=True` sehingga mengambil seluruh sisa ruang vertikal dan horizontal jendela.
   - `self.tree` memiliki 6 kolom dengan lebar dan perataan teks (`anchor="w"` untuk nama file agar rapi di kiri, `anchor="center"` untuk angka/kategori).
   - `tag_configure("genap", ...)` dan `tag_configure("ganjil", ...)` memberi efek baris selang-seling agar mudah dibaca.
   - `CTkScrollbar` dihubungkan dua arah dengan `self.tree` (`command=self.tree.yview` dan `yscrollcommand=scroll.set`).
   - `self.tree.bind("<Double-1>", self.buka_preview_gambar)` membuat klik ganda pada baris tabel langsung membuka preview gambar.

#### 5.4 `buat_kartu_stat(self, parent, judul, warna_aksen, kolom)` (Baris 408–448)
- `height=0` pada `card` dan `isi` serta `height=44` pada garis aksen kiri (`aksen`) sangat penting di CustomTkinter karena secara default `CTkFrame` memiliki tinggi `200px`. Dengan menyetel tinggi ringkas, kartu ringkasan tidak boros tempat dan tabel di bawahnya menjadi jauh lebih panjang.
- Garis aksen kiri (`width=4`, warna hijau `#059669` untuk YOLO11n dan biru `#2563EB` untuk YOLO11s) memberi pembeda visual yang jelas antar model.

#### 5.5 `pilih_folder(self)` & `mulai_thread(self)` (Baris 450–460)
```python
def mulai_thread(self):
    self.btn_jalan.configure(state="disabled", text="⏳  Memproses...")
    self.progress_var.set(0.0)
    self.progress.set(0.0)
    self.lbl_status.configure(text="Menyiapkan model YOLO11...")
    threading.Thread(target=self.jalankan_deteksi, daemon=True).start()
```
- `state="disabled"` mencegah pengguna menekan tombol berkali-kali saat proses sedang berjalan.
- `daemon=True` memastikan jika pengguna menutup jendela aplikasi di tengah proses, thread latar belakang ikut berhenti dan tidak menggantung di memori OS.

#### 5.6 `jalankan_deteksi(self)` (Baris 462–617)
Tahapan rinci di dalam method ini:

1. **Baca Input & Validasi Awal (Baris 463–478)**:
   - Mengambil `folder`, `conf` (dibulatkan 2 desimal), dan status checkbox `simpan`.
   - Jika folder tidak ditemukan atau tidak berisi file gambar (`.jpg`, `.jpeg`, `.png`, `.webp`), munculkan pesan peringatan lewat `self.root.after(0, ...)` lalu hentikan proses dengan aman.

2. **Persiapan Ulang State (Baris 480–491)**:
   - Mengosongkan `self.data_hasil`, `self.ringkasan_model`, dan seluruh baris lama di `self.tree`.
   - Membuat folder `hasil_foto/yolo11n` dan `hasil_foto/yolo11s` jika `simpan=True`.
   - `total_langkah = len(daftar_foto) * len(DAFTAR_MODEL)` digunakan untuk menghitung persentase progress bar (misalnya 18 foto × 2 model = 36 langkah).

3. **Loop Model & Inferensi Per Foto (Baris 494–586)**:
   - Untuk setiap `(kode_model, file_weight, label_tampil)` di `DAFTAR_MODEL`:
     - `model = YOLO(file_weight)` memuat model pretrained.
     - Untuk setiap foto di `daftar_foto`:
       - Mengukur waktu mulai `t0 = time.perf_counter()`.
       - Menjalankan deteksi:
         ```python
         results = model.predict(
             source=path_foto,
             conf=conf,
             classes=[KELAS_BIRD_COCO],
             save=False,
             verbose=False,
         )
         ```
         - `conf=conf`: hanya objek dengan skor kepercayaan ≥ threshold yang diambil.
         - `classes=[14]`: filter khusus kelas `bird`.
         - `save=False`: menonaktifkan penyimpanan default Ultralytics (yang biasanya membuat folder `runs/detect/predict...`) karena kita menyimpan langsung ke path rapi kita sendiri lewat `results[0].save(filename=...)`.
         - `verbose=False`: mematikan log panjang bawaan Ultralytics agar output terminal tetap bersih dan terstruktur.
       - Menghitung durasi inferensi: `waktu_ms = (time.perf_counter() - t0) * 1000`.
       - Mengekstrak confidence seluruh bounding box burung yang terdeteksi:
         ```python
         bird_confs = [float(b.conf[0]) for b in results[0].boxes]
         jml_bird = len(bird_confs)
         avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0
         ```
       - Menyimpan dictionary hasil ke `self.data_hasil`.
       - **Update GUI secara thread-safe**:
         ```python
         self.root.after(
             0,
             lambda b=baris_ui, t=tag, p=pct: (
                 self.tree.insert("", "end", values=b, tags=(t,)),
                 self.progress_var.set(p),
                 self.progress.set(p / 100.0),
             ),
         )
         ```
         > **Catatan teknis penting**: Penggunaan argumen default `b=baris_ui, t=tag, p=pct` pada `lambda` bertujuan mengunci (*capture by value*) nilai pada iterasi saat ini agar tidak tertimpa oleh iterasi berikutnya sebelum `root.after` sempat dijalankan.
   - Setelah seluruh foto selesai diproses oleh 1 model:
     - Memanggil `hitung_rekap_kondisi` dan menghitung `rata_ms = total_ms / len(daftar_foto)`.
     - Memperbarui kartu statistik (`lbl_val` & `lbl_sub`) dengan total bird, confidence keseluruhan, dalam sangkar, luar sangkar, dan ms/foto.
     - Mencatat ringkasan ke `riwayat_log.txt`.

4. **Rekap Terminal & Auto-Export (Baris 595–617)**:
   - Mencetak tabel rekap rapi di terminal untuk kedua model (`YOLO11n` dan `YOLO11s`).
   - Memanggil `self.simpan_csv(FILE_CSV)` dan `self.simpan_excel(FILE_EXCEL)` secara otomatis.
   - Memanggil `self.selesai_proses(...)` untuk mengaktifkan kembali tombol dan menampilkan pesan selesai.

#### 5.7 `buka_preview_gambar(self, event=None)` (Baris 623–662)
- Mengecek apakah ada baris yang sedang dipilih (`self.tree.selection()`). Jika belum, tampilkan info meminta user memilih baris terlebih dahulu.
- Mengambil 6 nilai kolom dari baris terpilih (`nama_file, kat, model_name, jml_bird, avg_conf, waktu_ms`) dan menyusun path gambar dari `MAP_FOLDER_MODEL`.
- Membuka jendela popup `CTkToplevel` (`win.after(100, win.lift)` memastikan jendela popup naik ke depan jendela utama di Windows).
- Memuat gambar via `Image.open`, mengecilkannya maksimal `900x620` dengan filter kualitas tinggi `Image.Resampling.LANCZOS` (tetap menjaga rasio aspek), lalu membungkusnya ke `ctk.CTkImage`.
- Menempelkannya ke `CTkLabel(text="", image=foto_ctk)` (`text=""` wajib agar teks default `"CTkLabel"` tidak muncul di atas foto) dan menyimpan referensi `lbl_img.image = foto_ctk`.

#### 5.8 `buka_galeri_model(self, model_name)` & `_buka_zoom` (Baris 664–811)
- Memeriksa keberadaan folder `hasil_foto/yolo11n` atau `hasil_foto/yolo11s` dan mengambil semua file gambar yang tersimpan.
- Membuat `info_map = {(row["Nama File"], row["Model"]): row for row in self.data_hasil}` untuk pencarian cepat *O(1)* informasi jumlah bird & confidence setiap foto.
- Menggunakan `ctk.CTkScrollableFrame` agar seluruh foto bisa di-scroll mulus dengan roda mouse tanpa perlu mengatur `tk.Canvas` manual.
- Menghitung posisi baris & kolom grid 4 kolom menggunakan `r, c = divmod(idx, 4)` (contoh: foto ke-0 → `(0, 0)`, foto ke-4 → `(1, 0)`, foto ke-5 → `(1, 1)`).
- Membuat kartu putih untuk setiap foto berisi thumbnail `230x180`, nama file, dan ringkasan deteksi, serta menyimpan setiap `thumb_ctk` ke `win.thumbs`.
- Mendefinisikan fungsi nested `_buka_zoom` yang membuka popup `CTkToplevel` beresolusi besar (`920x640`) saat pengguna mengklik kartu, gambar, nama file, maupun subjudul (`for widget in (card, lbl_img, lbl_nama, lbl_sub): widget.bind("<Button-1>", _buka_zoom)`).

#### 5.9 `simpan_csv`, `simpan_excel`, `export_csv`, `export_excel` (Baris 813–839)
- `simpan_csv`: Menulis `self.data_hasil` ke CSV dengan `index=False` agar tidak ada kolom nomor baris tambahan `0, 1, 2...`.
- `simpan_excel`: Menulis 2 sheet dalam satu file `.xlsx` menggunakan `openpyxl`:
  1. **`Detail per Foto`**: seluruh baris hasil deteksi per foto untuk YOLO11n dan YOLO11s.
  2. **`Ringkasan Model`**: perbandingan agregat total bird, rata-rata confidence keseluruhan/dalam/luar sangkar, dan rata-rata ms/foto.
- `export_csv` & `export_excel`: Memvalidasi bahwa `self.data_hasil` tidak kosong, lalu membuka dialog simpan file agar user bisa mengekspor ulang ke lokasi mana pun.

---

### Bagian 6 — Entry Point Program (Baris 842–847)

```python
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = AplikasiDeteksiBurung(root)
    root.mainloop()
```

- `if __name__ == "__main__":` adalah standar praktik terbaik Python agar kode eksekusi GUI hanya jalan saat `deteksi.py` dijalankan langsung, bukan ketika di-import oleh skrip lain/testing.
- `ctk.set_appearance_mode("light")` memaksa tampilan terang yang bersih dan konsisten di semua sistem operasi.
- `ctk.set_default_color_theme("blue")` menetapkan warna aksen default biru.
- `root.mainloop()` menjalankan loop peristiwa GUI yang terus menunggu interaksi pengguna sampai jendela ditutup.

---

## 3. Contoh Struktur Data di Memori

Agar mudah membayangkan data yang diproses di balik layar:

- **Contoh 1 item di `self.data_hasil`**:
  ```python
  {
      "Nama File": "310124023848_bukti_1.jpeg",
      "Kategori": "Dalam Sangkar",
      "Model": "yolo11s",
      "Jumlah Bird": 1,
      "Rata-rata Confidence": 0.43,
      "Waktu (ms)": 343.2,
  }
  ```
- **Contoh 1 item di `self.ringkasan_model`**:
  ```python
  {
      "Model": "yolo11s",
      "Total Bird": 22,
      "Rata-rata Conf Keseluruhan": 0.69,
      "Rata-rata Conf Dalam Sangkar": 0.61,
      "Rata-rata Conf Luar Sangkar": 0.81,
      "Rata-rata Waktu (ms/foto)": 245.9,
  }
  ```

---

## 4. Tanya Jawab (Persiapan Presentasi / Evaluasi Dosen)

1. **Apa perbedaan utama `YOLO11n` dan `YOLO11s`?**
   - Keduanya sama-sama model deteksi objek *one-stage* generasi Ultralytics YOLO11. Perbedaannya ada pada skala arsitektur (jumlah layer/channel & parameter): `YOLO11n` (*Nano*) lebih kecil dan lebih cepat (ms/foto lebih rendah), sedangkan `YOLO11s` (*Small*) lebih besar sehingga representasi fiturnya lebih kaya dan umumnya mampu mendeteksi lebih banyak burung di kondisi sulit (seperti terhalang jeruji sangkar).
2. **Kenapa confidence di dalam sangkar cenderung lebih rendah daripada di luar sangkar?**
   - Di dalam sangkar terjadi **oklusi parsial** (*partial occlusion*) oleh jeruji besi/kayu yang memotong siluet tubuh burung serta perbedaan pencahayaan/bayangan di dalam sangkar, sehingga keyakinan (*confidence score*) model menurun dibanding burung di ruang terbuka (luar sangkar).
3. **Kenapa memakai `classes=[14]` pada `model.predict()`?**
   - Karena model pretrained YOLO11 dilatih pada dataset COCO yang memiliki 80 kelas. ID `14` adalah kelas `bird`, sehingga deteksi difokuskan hanya pada burung dan tidak memunculkan *false positive* dari objek lain.
4. **Mengapa proses deteksi harus memakai `threading.Thread` dan `root.after(0, ...)`?**
   - Inferensi AI berjalan berurutan untuk banyak foto dan memakan waktu beberapa detik. Jika dijalankan di *main thread*, GUI tidak bisa merespons klik atau menggambar ulang progress bar (*Not Responding*). Dengan `threading.Thread`, inferensi berjalan di background, lalu setiap update UI dijadwalkan kembali ke *main thread* menggunakan `root.after(0, ...)` agar *thread-safe*.
5. **Mengapa `ttk.Treeview` tetap dipakai padahal GUI sudah pindah ke CustomTkinter?**
   - CustomTkinter memang tidak menyediakan widget tabel bawaan. Praktik standarnya adalah mempertahankan `ttk.Treeview` lalu menyelaraskan tampilannya (warna background, font, seleksi, header) via `ttk.Style` serta memasangkannya dengan `ctk.CTkScrollbar`.
6. **Mengapa referensi gambar disimpan di `lbl_img.image = foto_ctk` dan `win.thumbs.append(thumb_ctk)`?**
   - Di Tkinter/CustomTkinter, objek gambar yang hanya disimpan di variabel lokal fungsi akan langsung dibersihkan oleh *garbage collector* Python begitu fungsi selesai dieksekusi, yang menyebabkan area gambar tampil kosong. Menyimpannya ke atribut widget/window menjaga gambar tetap hidup selama jendela terbuka.
