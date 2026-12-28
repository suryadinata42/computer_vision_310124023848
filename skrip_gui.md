# Panduan Belajar dari 0: Penjelasan Setiap Baris `gui.py`

Dokumen ini menjelaskan **`gui.py` (Baris 1 sampai Baris 397)** dari nol dengan bahasa yang sangat sederhana, cocok untuk pemula yang belum paham Python maupun GUI desktop.

> **Apa tugas `gui.py`?**
> Jika `model.py` adalah **dapurnya** (tempat AI bekerja), maka `gui.py` adalah **ruang makan & pelayannya**: ia menggambar jendela aplikasi, tombol, slider, progress bar, tabel hasil, preview foto, dan galeri. Saat pengguna klik tombol *"Jalankan Perbandingan"*, `gui.py` memanggil fungsi di `model.py` untuk bekerja di latar belakang, lalu menampilkan hasilnya ke layar.

---

## Kamus Dasar GUI & OOP (Baca Ini Dulu!)

Pahami 7 konsep ini dulu agar seluruh isi `gui.py` langsung terasa masuk akal:

1. **`class` & `self`**:
   - `class AplikasiDeteksiBurung:` ibarat **cetak biru (blueprint)** aplikasi kita.
   - `def __init__(self, root):` adalah fungsi yang otomatis jalan pertama kali saat aplikasi dibuat.
   - `self.` artinya **"milik aplikasi ini sendiri"** — supaya variabel seperti `self.tree` (tabel) atau `self.progress` (progress bar) bisa diakses dari semua fungsi di dalam class yang sama.
2. **Widget**: Komponen visual di layar:
   - `CTkFrame` = kotak wadah/pembungkus untuk mengelompokkan komponen.
   - `CTkLabel` = teks (atau tempat menempel gambar).
   - `CTkEntry` = kotak input teks (seperti input nama folder).
   - `CTkButton` = tombol yang bisa diklik (`command=...` menentukan fungsi apa yang jalan saat diklik).
   - `CTkSlider` = penggeser angka (untuk *Confidence*).
   - `CTkCheckBox` = kotak centang (benar/salah).
   - `CTkProgressBar` = bilah progres `0.0` (0%) sampai `1.0` (100%).
   - `CTkToplevel` = jendela popup baru (untuk Preview gambar & Galeri).
   - `ttk.Treeview` = tabel baris & kolom (dipinjam dari Tkinter standar karena CustomTkinter belum punya tabel bawaan).
3. **Tata Letak `.pack(...)` & `.grid(...)`**:
   - `.pack()` = menumpuk widget dari atas ke bawah (atau kiri ke kanan dengan `side="left"` / `side="right"`).
   - `fill="x"` = melebar penuh ke samping; `fill="both", expand=True` = memenuhi seluruh sisa ruang kosong layar.
   - `padx` / `pady` = jarak spasi di kiri-kanan (`x`) dan atas-bawah (`y`) dalam satuan piksel. Contoh `padx=(0, 8)` artinya kiri `0px`, kanan `8px`.
   - `.grid(row=0, column=0)` = menaruh widget seperti kotak Excel (baris & kolom).
4. **Warna Hex (`"#FFFFFF"`, `"#0F172A"`, dll.)**: Kode warna komputer. `#FFFFFF` = putih, `#0F172A` = hitam kebiruan gelap, `#2563EB` = biru, `#059669` = hijau.
5. **`lambda`**: Fungsi mini satu baris tanpa nama. Dipakai saat kita perlu memanggil fungsi sambil menitipkan argumen, misalnya `command=lambda: self.buka_galeri_model("yolo11n")`.
6. **Unpacking Dictionary (`**gaya_sekunder`)**: Tanda `**` artinya *"bongkar isi kamus ini lalu masukkan semua isinya sebagai pengaturan tombol"* supaya kita tidak perlu mengetik ulang warna/border yang sama berkali-kali.
7. **`threading.Thread` & `self.root.after(0, ...)`**:
   - Proses AI memakan waktu beberapa detik. Kalau dijalankan langsung di jalur utama GUI, jendela akan macet (*Not Responding*).
   - Solusinya: AI dijalankan di jalur terpisah (**background thread**), lalu setiap kali mau mengubah teks/tabel di layar, ia titip pesan ke jalur utama GUI lewat `self.root.after(0, ...)`.

---

## Penjelasan Baris demi Baris (`gui.py`)

### Bagian Awal — Import Library (Baris 1–7)

```python
import os
import threading
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
from PIL import Image

import model
```

- **Baris 1 (`import os`)**: Untuk mengecek apakah file/folder hasil gambar ada dan menyusun alamat file (`os.path.join`).
- **Baris 2 (`import threading`)**: Untuk menjalankan proses deteksi AI di *background thread* agar jendela GUI tetap lancar dan bisa digerakkan.
- **Baris 3 (`from tkinter import ttk, filedialog, messagebox`)**:
  - `ttk`: untuk membuat tabel (`ttk.Treeview`) dan mengatur warnanya (`ttk.Style`).
  - `filedialog`: untuk jendela pilih folder (`Browse...`) dan jendela simpan file (`Save As`).
  - `messagebox`: untuk jendela pesan kecil (Info, Peringatan, Error).
- **Baris 4 (`import customtkinter as ctk`)**: Pustaka GUI modern berbasis Tkinter (disingkat `ctk`).
- **Baris 5 (`from PIL import Image`)**: Pustaka *Pillow* untuk membuka foto hasil deteksi dan mengecilkan ukurannya (*thumbnail*) sebelum ditampilkan di layar.
- **Baris 7 (`import model`)**: **Menghubungkan `gui.py` dengan `model.py`!** Begitu baris ini dijalankan, baris 1–7 di `model.py` otomatis jalan (mencetak NIM & Waktu di terminal), dan kita bisa mengakses `model.NIM`, `model.FILE_CSV`, `model.jalankan_perbandingan(...)`, dll.

---

### Bagian 1 — Kelas Utama Antarmuka GUI (Baris 10–215)

#### 1A. Fungsi `__init__` — Persiapan Jendela & Variabel (Baris 11–30)
```python
class AplikasiDeteksiBurung:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Perbandingan Deteksi Burung — YOLO11n vs YOLO11s (NIM: {model.NIM})")
        self.root.geometry("1080x720")
        self.root.minsize(920, 620)
        self.root.configure(fg_color="#F4F6F9")

        self.folder_foto = ctk.StringVar(value=model.DEFAULT_FOLDER_FOTO)
        self.conf_var = ctk.DoubleVar(value=0.20)
        self.simpan_gambar = ctk.BooleanVar(value=True)

        self.data_hasil = []
        self.ringkasan_model = []

        self.font_judul = ctk.CTkFont("Segoe UI", 17, "bold")
        self.font_bold = ctk.CTkFont("Segoe UI", 12, "bold")
        self.font_teks = ctk.CTkFont("Segoe UI", 12)

        self.buat_antarmuka()
```
- **Baris 12–13**: Menerima jendela utama `root` dan menyimpannya di `self.root`.
- **Baris 14**: Mengatur teks judul di bagian paling atas jendela Windows (mengambil `model.NIM` dari `model.py`).
- **Baris 15**: Ukuran jendela saat pertama dibuka: lebar `1080` piksel, tinggi `720` piksel.
- **Baris 16**: Batas ukuran paling kecil jika pengguna mengecilkan jendela (`920x620`) supaya tombol tidak bertabrakan.
- **Baris 17**: Mengatur warna latar belakang jendela utama menjadi abu-abu muda bersih (`#F4F6F9`).
- **Baris 19–21**: Variabel khusus GUI yang otomatis terhubung ke input:
  - `self.folder_foto` (`StringVar`) = menyimpan teks nama folder, default `"foto"`.
  - `self.conf_var` (`DoubleVar`) = menyimpan angka desimal slider, default `0.20`.
  - `self.simpan_gambar` (`BooleanVar`) = menyimpan status centang (`True` = dicentang).
- **Baris 23–24**: List kosong untuk menyimpan hasil terakhir yang dikirim dari `model.py`.
- **Baris 26–28**: Menyiapkan 3 jenis huruf (*font*) `Segoe UI` sekali saja agar bisa dipakai ulang di seluruh GUI: judul (`17 bold`), label/tombol tebal (`12 bold`), dan teks biasa (`12`).
- **Baris 30**: Memanggil fungsi `self.buat_antarmuka()` untuk menggambar seluruh komponen GUI.

#### 1B. Header Atas (Baris 32–45)
```python
    def buat_antarmuka(self):
        header = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=0, border_width=1, border_color="#E2E8F0")
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text=f"Bird Detection YOLO11n vs YOLO11s  (NIM {model.NIM})",
            font=self.font_judul,
            text_color="#0F172A",
        ).pack(side="left", padx=20, pady=14)
        ctk.CTkLabel(
            header,
            text=f"●  {model.WAKTU_MULAI}",
            font=self.font_bold,
            text_color="#2563EB",
        ).pack(side="right", padx=20, pady=14)
```
- **Baris 33–34**: Membuat kotak putih polos (`fg_color="#FFFFFF"`) di bagian atas dengan sudut tajam (`corner_radius=0`) dan garis tepi 1 piksel (`border_width=1`), lalu dipasang melebar penuh (`fill="x"`).
- **Baris 35–40**: Menaruh teks judul aplikasi di sebelah **kiri** (`side="left"`).
- **Baris 41–45**: Menaruh teks stempel waktu mulai (`model.WAKTU_MULAI`) berwarna biru di sebelah **kanan** (`side="right"`).

#### 1C. Panel Kontrol: Folder Dataset, Slider Confidence, & Checkbox Simpan (Baris 47–94)
```python
        panel = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
        panel.pack(fill="x", padx=20, pady=(14, 10))

        baris_folder = ctk.CTkFrame(panel, fg_color="transparent")
        baris_folder.pack(fill="x", padx=14, pady=(12, 8))
        ctk.CTkLabel(baris_folder, text="Folder Dataset", width=110, anchor="w", font=self.font_bold).pack(side="left")
        ctk.CTkEntry(baris_folder, textvariable=self.folder_foto, height=34, font=self.font_teks).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )
        ctk.CTkButton(
            baris_folder,
            text="Browse...",
            width=95,
            height=34,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#1E293B",
            font=self.font_bold,
            command=self.pilih_folder,
        ).pack(side="left")
```
- **Baris 47–48**: Membuat kartu putih dengan sudut membulat (`corner_radius=10`) sebagai wadah input kontrol.
- **Baris 50–51**: Membuat baris transparan ke-1 di dalam `panel` untuk input folder.
- **Baris 52**: Label `"Folder Dataset"`, lebar tetap `110px`, rata kiri (`anchor="w"` = *west*/barat).
- **Baris 53–55**: Kotak ketik `CTkEntry` yang terhubung ke `self.folder_foto`. `expand=True` membuatnya otomatis memanjang memenuhi ruang tersisa di tengah.
- **Baris 56–66**: Tombol `"Browse..."`. Saat diklik (`command=self.pilih_folder`), jendela pilih folder Windows terbuka. `hover_color` adalah warna tombol saat disentuh kursor mouse.

```python
        baris_opsi = ctk.CTkFrame(panel, fg_color="transparent")
        baris_opsi.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkLabel(baris_opsi, text="Confidence", width=110, anchor="w", font=self.font_bold).pack(side="left")
        ctk.CTkSlider(
            baris_opsi,
            from_=0.10,
            to=0.90,
            number_of_steps=80,
            variable=self.conf_var,
            width=200,
            command=lambda v: self.lbl_conf.configure(text=f"{float(v):.2f}"),
        ).pack(side="left")
        self.lbl_conf = ctk.CTkLabel(
            baris_opsi,
            text=f"{self.conf_var.get():.2f}",
            width=48,
            fg_color="#EFF6FF",
            text_color="#1D4ED8",
            corner_radius=6,
            font=self.font_bold,
        )
        self.lbl_conf.pack(side="left", padx=(8, 18))
        ctk.CTkCheckBox(
            baris_opsi,
            text="Simpan foto hasil ke hasil_foto/yolo11n & hasil_foto/yolo11s",
            variable=self.simpan_gambar,
            font=self.font_teks,
        ).pack(side="left")
```
- **Baris 68–70**: Baris transparan ke-2 di dalam `panel` + label `"Confidence"`.
- **Baris 71–79**: Penggeser `CTkSlider` dari `0.10` sampai `0.90` dengan `number_of_steps=80` (sehingga tiap lompatan tepat `0.01`). Setiap kali digeser, `lambda v: ...` langsung memperbarui teks pada kotak angka `self.lbl_conf` dengan 2 angka di belakang koma (`.2f`).
- **Baris 80–89**: Kotak kecil biru muda (`self.lbl_conf`) yang menampilkan nilai slider saat ini (awal `0.20`).
- **Baris 90–95**: Kotak centang `CTkCheckBox` yang terhubung ke `self.simpan_gambar`.

#### 1D. Baris Tombol Aksi (Baris 97–156)
```python
        baris_btn = ctk.CTkFrame(self.root, fg_color="transparent")
        baris_btn.pack(fill="x", padx=20, pady=(0, 8))

        self.btn_jalan = ctk.CTkButton(
            baris_btn,
            text="▶  Jalankan Perbandingan",
            height=36,
            fg_color="#0F172A",
            hover_color="#334155",
            font=self.font_bold,
            command=self.mulai_thread,
        )
        self.btn_jalan.pack(side="left", padx=(0, 8))
```
- **Baris 97–109**: Wadah baris tombol dan tombol utama gelap **`▶ Jalankan Perbandingan`** (`self.btn_jalan`). Disimpan ke `self.` karena saat proses berjalan kita perlu menonaktifkannya (`state="disabled"`) lalu mengaktifkannya lagi setelah selesai.

```python
        gaya_sekunder = dict(
            height=36,
            fg_color="#FFFFFF",
            hover_color="#F1F5F9",
            text_color="#1E293B",
            border_width=1,
            border_color="#CBD5E1",
            font=self.font_bold,
        )
        ctk.CTkButton(baris_btn, text="Export CSV", width=100, command=self.export_csv, **gaya_sekunder).pack(
            side="left", padx=3
        )
        ctk.CTkButton(baris_btn, text="Export Excel", width=105, command=self.export_excel, **gaya_sekunder).pack(
            side="left", padx=3
        )
        ctk.CTkButton(
            baris_btn, text="Lihat Gambar", width=115, command=lambda: self.buka_preview_gambar(None), **gaya_sekunder
        ).pack(side="left", padx=(10, 3))
        ctk.CTkButton(..., text="Full YOLO11n", ..., command=lambda: self.buka_galeri_model("yolo11n")).pack(side="left", padx=3)
        ctk.CTkButton(..., text="Full YOLO11s", ..., command=lambda: self.buka_galeri_model("yolo11s")).pack(side="left", padx=3)
```
- **Baris 111–119**: Dictionary `gaya_sekunder` berisi pengaturan tampilan bersama (putih dengan garis tepi abu-abu) agar tidak ditulis berulang untuk 3 tombol berikutnya.
- **Baris 120–128**: Tombol **`Export CSV`**, **`Export Excel`**, dan **`Lihat Gambar`** memakai `**gaya_sekunder`.
- **Baris 129–156**: Tombol **`Full YOLO11n`** (aksen hijau lembut) dan **`Full YOLO11s`** (aksen biru lembut) yang memanggil `self.buka_galeri_model(...)` sesuai nama modelnya.

#### 1E. Status, Progress Bar, & 2 Kartu Statistik (Baris 158–173 & 204–215)
```python
        self.lbl_status = ctk.CTkLabel(self.root, text="Siap dijalankan.", anchor="w", text_color="#64748B", font=self.font_teks)
        self.lbl_status.pack(fill="x", padx=22, pady=(2, 4))
        self.progress = ctk.CTkProgressBar(self.root, height=8, corner_radius=4)
        self.progress.set(0.0)
        self.progress.pack(fill="x", padx=20, pady=(0, 10))

        baris_stat = ctk.CTkFrame(self.root, fg_color="transparent")
        baris_stat.pack(fill="x", padx=20, pady=(0, 10))
        baris_stat.columnconfigure(0, weight=1)
        baris_stat.columnconfigure(1, weight=1)

        self.kartu_stat = {
            "yolo11n": self.buat_kartu_stat(baris_stat, "YOLO11n  (Nano — Lebih Ringan & Cepat)", "#059669", 0),
            "yolo11s": self.buat_kartu_stat(baris_stat, "YOLO11s  (Small — Lebih Akurat)", "#2563EB", 1),
        }
```
- **Baris 158–162**: Teks status proses (`self.lbl_status`) dan progress bar tipis 8px (`self.progress`) yang dimulai dari `0.0` (kosong).
- **Baris 164–167**: Wadah 2 kartu statistik. `columnconfigure(0, weight=1)` dan `columnconfigure(1, weight=1)` membagi lebar layar persis **50% kiri : 50% kanan**.
- **Baris 169–172**: Memanggil fungsi pembantu `buat_kartu_stat` (baris 204–215) untuk membuat kartu putih YOLO11n (kolom 0, judul hijau) dan kartu YOLO11s (kolom 1, judul biru). Masing-masing mengembalikan 2 label (`lbl_val` untuk angka utama dan `lbl_sub` untuk detail Dalam/Luar/ms) agar nanti bisa diperbarui.

#### 1F. Tabel Hasil `ttk.Treeview` & Scrollbar (Baris 174–202)
```python
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF", foreground="#1E293B", rowheight=28, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#F1F5F9", foreground="#334155", relief="flat", font=("Segoe UI", 10, "bold"), padding=(8, 8))
        style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1D4ED8")])

        frame_tabel = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
        frame_tabel.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        kolom = ("file", "kategori", "model", "jumlah_bird", "avg_conf", "waktu_ms")
        self.tree = ttk.Treeview(frame_tabel, columns=kolom, show="headings")
        judul_kolom = {
            "file": ("Nama File", 250, "w"),
            "kategori": ("Kategori", 130, "center"),
            "model": ("Model", 120, "center"),
            "jumlah_bird": ("Jumlah Bird", 100, "center"),
            "avg_conf": ("Rata-rata Confidence", 140, "center"),
            "waktu_ms": ("Waktu (ms)", 100, "center"),
        }
        for key, (teks, lebar, rata) in judul_kolom.items():
            self.tree.heading(key, text=teks)
            self.tree.column(key, width=lebar, anchor=rata)

        scroll = ctk.CTkScrollbar(frame_tabel, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=6, pady=8)
        self.tree.bind("<Double-1>", self.buka_preview_gambar)
```
- **Baris 174–178**: Mengubah gaya `ttk.Treeview` agar tidak terlihat kaku: memakai tema `"clam"`, baris putih tinggi `28px`, judul kolom abu-abu muda `#F1F5F9`, dan baris yang diklik (`selected`) tersorot biru muda `#DBEAFE`.
- **Baris 180–181**: Kartu putih pembungkus tabel dengan `fill="both", expand=True` agar tabel selalu mengambil seluruh sisa ruang bawah jendela.
- **Baris 183–195**: Membuat tabel 6 kolom (`show="headings"` menyembunyikan kolom kosong bawaan di paling kiri), lalu loop `for` mengatur judul, lebar piksel, dan perataan teks tiap kolom.
- **Baris 197–200**: Membuat `CTkScrollbar` vertikal di kanan tabel dan menghubungkannya dua arah dengan `self.tree` (menggeser scrollbar menggeser tabel, dan menggulir mouse di tabel menggerakkan scrollbar).
- **Baris 201 (`self.tree.bind("<Double-1>", self.buka_preview_gambar)`)**: Mengikat aksi **klik kiri 2 kali** (`<Double-1>`) pada baris tabel agar langsung membuka jendela preview gambar.

---

### Bagian 2 — Kontrol Input & Eksekusi Thread (Baris 217–276)

```python
    # 2. Kontrol Input & Eksekusi Thread
    def pilih_folder(self):
        folder = filedialog.askdirectory(title="Pilih Folder Berisi Foto Uji")
        if folder:
            self.folder_foto.set(folder)

    def mulai_thread(self):
        self.btn_jalan.configure(state="disabled", text="⏳  Memproses...")
        self.progress.set(0.0)
        self.lbl_status.configure(text="Menyiapkan model YOLO11...")
        self.data_hasil = []
        self.ringkasan_model = []
        self.bersihkan_tabel()
        threading.Thread(target=self.jalankan_di_background, daemon=True).start()
```
- **Baris 218–221 (`pilih_folder`)**: Membuka jendela pemilihan folder OS. Jika pengguna memilih folder (tidak menekan Cancel), alamat folder dimasukkan ke `self.folder_foto`.
- **Baris 223–230 (`mulai_thread`)**: Dijalankan saat tombol *"Jalankan Perbandingan"* diklik:
  - Menonaktifkan tombol agar tidak diklik dua kali.
  - Mereset progress bar ke `0.0`, mengosongkan data lama, dan membersihkan isi tabel.
  - Membuat thread baru (`threading.Thread(..., daemon=True).start()`) untuk menjalankan `self.jalankan_di_background`. `daemon=True` artinya jika jendela ditutup paksa, thread otomatis ikut mati.

```python
    def jalankan_di_background(self):
        folder = self.folder_foto.get()
        conf = round(self.conf_var.get(), 2)
        simpan = self.simpan_gambar.get()

        try:
            data_hasil, ringkasan_model = model.jalankan_perbandingan(
                folder=folder,
                conf=conf,
                simpan=simpan,
                on_status=lambda teks: self.root.after(0, self.ubah_status, teks),
                on_baris=lambda baris, prog: self.root.after(0, self.tambah_baris_dan_progres, baris, prog),
                on_model_selesai=lambda km, tb, rkp, rm: self.root.after(0, self.perbarui_kartu, km, tb, rkp, rm),
            )
            self.data_hasil = data_hasil
            self.ringkasan_model = ringkasan_model
            pesan = f"Selesai! Tersimpan di '{model.FOLDER_HASIL}/', {model.FILE_CSV} & {model.FILE_EXCEL}"
            self.root.after(0, self.selesai_proses, pesan)
        except Exception as e:
            model.tulis_log(f"ERROR EKSEKUSI: {e}")
            self.root.after(0, lambda err=e: messagebox.showerror("Error", str(err)))
            self.root.after(0, self.selesai_proses, f"Error: {e}")
```
- **Baris 232–235**: Membaca input terakhir dari GUI (`folder`, `conf`, `simpan`).
- **Baris 237–245**: Memanggil fungsi otak di `model.py`: `model.jalankan_perbandingan(...)` sambil mengirimkan 3 callback:
  - `on_status`: tiap kali `model.py` melapor status baru, jadwalkan `self.ubah_status` di thread utama lewat `self.root.after(0, ...)`.
  - `on_baris`: tiap selesai 1 foto, tambahkan baris ke tabel dan majukan progress bar lewat `self.tambah_baris_dan_progres`.
  - `on_model_selesai`: tiap selesai 1 model, perbarui kartu ringkasan lewat `self.perbarui_kartu`.
- **Baris 246–249**: Menyimpan hasil akhir ke `self.data_hasil` & `self.ringkasan_model`, lalu memanggil `self.selesai_proses` untuk mengaktifkan tombol kembali.
- **Baris 250–253 (`except Exception as e:`)**: Jika terjadi kesalahan (misalnya folder tidak ditemukan atau tidak ada foto), catat error ke log, munculkan kotak pesan merah `showerror`, dan aktifkan tombol kembali.
- **Baris 255–275**: Lima fungsi kecil pembaru layar yang dijalankan aman di thread utama:
  - `ubah_status`: mengganti teks status.
  - `bersihkan_tabel`: menghapus semua baris lama di tabel.
  - `tambah_baris_dan_progres`: menyisipkan 1 baris ke akhir tabel (`"end"`) dan mengatur nilai progress bar.
  - `perbarui_kartu`: mengisi angka total bird, rata-rata confidence, dan ms/foto pada kartu `yolo11n` atau `yolo11s`.
  - `selesai_proses`: menampilkan pesan selesai dan mengembalikan tombol menjadi `state="normal"`.

---

### Bagian 3 — Preview Gambar & Galeri Model (Baris 277–371)

#### 3A. Helper `tampilkan_gambar` (Baris 278–291)
```python
    def tampilkan_gambar(self, parent, judul, info_teks, path_gambar):
        win = ctk.CTkToplevel(parent)
        win.title(judul)
        win.configure(fg_color="#FFFFFF")
        win.after(100, win.lift)

        ctk.CTkLabel(win, text=info_teks, font=self.font_bold, text_color="#0F172A").pack(fill="x", padx=16, pady=(12, 8))

        img = Image.open(path_gambar)
        img.thumbnail((900, 620), Image.Resampling.LANCZOS)
        foto_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)

        lbl_img = ctk.CTkLabel(win, text="", image=foto_ctk)
        lbl_img.image = foto_ctk
        lbl_img.pack(padx=16, pady=(0, 16))
```
- **Baris 278**: Satu fungsi serbaguna untuk membuka jendela popup gambar — dipakai bersama oleh **`Lihat Gambar`** maupun **zoom di Galeri**.
- **Baris 279–282**: Membuat jendela baru (`CTkToplevel`) berlatar putih. `win.after(100, win.lift)` memastikan jendela popup muncul di depan jendela utama (tidak ngumpet di belakang).
- **Baris 284**: Menampilkan teks informasi foto (nama file, model, jumlah bird, confidence, ms) di atas gambar.
- **Baris 286–288**:
  - `Image.open(path_gambar)` membuka file gambar dari hard disk.
  - `img.thumbnail((900, 620), Image.Resampling.LANCZOS)` mengecilkan gambar secara proporsional maksimal lebar 900 / tinggi 620 dengan filter halus `LANCZOS` supaya pas di layar laptop.
  - `ctk.CTkImage(...)` mengubahnya menjadi objek gambar tajam untuk layar High-DPI.
- **Baris 290–292**: Menempel gambar ke `CTkLabel` (`text=""` wajib diisi kosong agar teks bawaan `"CTkLabel"` tidak muncul menimpa foto). Baris **`lbl_img.image = foto_ctk`** sangat penting: menyimpan referensi gambar agar tidak langsung dihapus oleh pembersih memori (*garbage collector*) Python!

#### 3B. `buka_preview_gambar` (Baris 294–307)
- **Baris 295–298**: Mengecek baris mana yang sedang diklik di tabel (`self.tree.selection()`). Jika belum ada yang dipilih, munculkan pesan info.
- **Baris 300–304**: Mengambil 6 isi kolom dari baris terpilih, lalu mengecek apakah file fotonya benar-benar ada di `hasil_foto/yolo11n/` atau `hasil_foto/yolo11s/`.
- **Baris 306–307**: Menyusun teks info lalu memanggil `self.tampilkan_gambar(...)`.

#### 3C. `buka_galeri_model` (Baris 309–371)
- **Baris 310–318**: Mengambil alamat folder hasil model (`yolo11n` atau `yolo11s`), mengecek apakah foldernya ada, lalu mengambil semua file gambar yang tersimpan (diurutkan A–Z).
- **Baris 320 (`info_map = {(r["Nama File"], r["Model"]): r for r in self.data_hasil}`)**: Membuat kamus pencarian cepat berdasarkan pasangan `(nama_file, model)` agar tiap kartu di galeri bisa langsung menampilkan jumlah bird & confidence-nya.
- **Baris 322–333**: Membuat jendela galeri berukuran `1060x700` dan judul petunjuk di atasnya.
- **Baris 335–338**: Membuat area yang bisa digulir ke atas-bawah (`CTkScrollableFrame`) dan membagi lebarnya menjadi **4 kolom sama besar** (`for c in range(4): grid_frame.columnconfigure(c, weight=1)`).
- **Baris 340 (`win.thumbs = []`)**: List penyimpan referensi seluruh thumbnail agar gambar-gambar di galeri tidak hilang karena *garbage collector*.
- **Baris 341–343**: Loop tiap foto. `r, c = divmod(idx, 4)` menghitung otomatis posisi baris `r` dan kolom `c` dalam grid 4 kolom (misal foto ke-0 di baris 0 kolom 0; foto ke-4 di baris 1 kolom 0; foto ke-5 di baris 1 kolom 1).
- **Baris 345–361**: Membuat kartu putih untuk tiap foto, mengecilkan gambar jadi thumbnail `220x170`, menampilkannya beserta nama file dan teks jumlah bird + confidence.
- **Baris 363–371**: Mengikat klik kiri (`<Button-1>`) pada kartu, gambar, nama file, dan subjudul agar begitu bagian mana saja di kartu diklik, langsung memanggil `self.tampilkan_gambar(...)` untuk menampilkan versi besar (zoom).

---

### Bagian 4 — Export Manual CSV & Excel (Baris 373–390)

```python
    # 4. Export Manual CSV & Excel
    def export_csv(self):
        if not self.data_hasil:
            messagebox.showinfo("Info", "Belum ada hasil deteksi.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile=model.FILE_CSV)
        if path:
            model.simpan_csv(self.data_hasil, path)
            messagebox.showinfo("Berhasil", f"CSV berhasil disimpan ke:\n{path}")
```
- **Baris 374–381 (`export_csv`)**:
  - Jika deteksi belum pernah dijalankan (`not self.data_hasil`), tampilkan info.
  - Membuka dialog *Save As* (`filedialog.asksaveasfilename`) dengan nama awal `hasil_perbandingan_yolo.csv`.
  - Jika pengguna memilih lokasi lalu klik Save, panggil `model.simpan_csv(...)` dan munculkan pesan berhasil.
- **Baris 383–390 (`export_excel`)**: Sama persis seperti `export_csv`, tetapi untuk format `.xlsx` dan memanggil `model.simpan_excel(...)` (2 sheet).

---

### Bagian 5 — Entry Point Program (Baris 391–397)

```python
# 5. Entry Point Program
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = AplikasiDeteksiBurung(root)
    root.mainloop()
```
- **Baris 392 (`if __name__ == "__main__":`)**: Menandakan kode di bawah ini hanya berjalan jika pengguna menjalankan langsung `python gui.py` (bukan saat `gui.py` di-import oleh file lain).
- **Baris 393**: Mengatur mode tampilan terang (*Light Mode*).
- **Baris 394**: Mengatur tema warna aksen biru bawaan CustomTkinter.
- **Baris 395 (`root = ctk.CTk()`)**: Menciptakan jendela kosong utama CustomTkinter.
- **Baris 396 (`app = AplikasiDeteksiBurung(root)`)**: Mengisi jendela kosong tersebut dengan seluruh antarmuka yang sudah kita rancang.
- **Baris 397 (`root.mainloop()`)**: Menyalakan aplikasi agar jendela tetap terbuka dan terus mendengarkan klik mouse / tombol sampai pengguna menutup jendela.

---

## Ringkasan 1 Menit (Untuk Presentasi ke Dosen)

> *"File `gui.py` adalah antarmuka desktop berbasis CustomTkinter (Light Mode) yang terhubung ke `model.py`. Pengguna dapat memilih folder dataset, mengatur slider confidence (default `0.20`), dan menekan tombol 'Jalankan Perbandingan'. Proses inferensi dijalankan di background thread (`threading.Thread`) agar GUI tidak macet, sementara setiap hasil per foto, progress bar, dan kartu ringkasan diperbarui secara aman ke layar lewat `root.after(0, ...)`. Setelah selesai, pengguna bisa klik ganda baris tabel untuk preview 1 gambar, membuka galeri 4 kolom Full YOLO11n / Full YOLO11s lengkap dengan zoom, serta mengekspor ulang CSV dan Excel."*
