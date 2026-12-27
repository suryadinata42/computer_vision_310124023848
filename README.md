# Deteksi Burung dalam Sangkar: Perbandingan YOLO11n vs YOLO11s

Proyek ini dibuat untuk memenuhi tugas mata kuliah **Computer Vision — Studi Kasus 19 (Burung di Dalam Sangkar)** dengan target deteksi kelas COCO `14` (`bird`).

Aplikasi berbasis desktop (**Python + CustomTkinter Light Mode**) ini membandingkan dua varian model Ultralytics YOLO11 secara langsung — **YOLO11n (Nano)** yang lebih ringan & cepat dan **YOLO11s (Small)** yang lebih akurat — terhadap 20 foto uji (13 foto dalam sangkar dan 7 foto luar sangkar).

## Identitas Mahasiswa
* **Nama:** Ripa Mei Sandi Suryadinata
* **NIM:** `310124023848`
* **Program Studi:** Teknik Informatika (TI)
* **Studi Kasus:** 19 — Burung di Dalam Sangkar

---

## Struktur Repositori
```text
computer_vision_310124023848/
├── bukti/                              # Screenshot terminal, GUI, & sumber_foto.txt
├── foto/                               # 20 foto uji (3 bukti NIM, 10 dalam sangkar, 7 luar sangkar)
├── hasil_foto/
│   ├── yolo11n/                        # Foto beranotasi hasil deteksi YOLO11n
│   └── yolo11s/                        # Foto beranotasi hasil deteksi YOLO11s
├── deteksi.py                          # Kode utama aplikasi GUI & komparasi model
├── skrip.md                            # Penjelasan lengkap kode deteksi.py baris per bagian
├── requirements.txt                    # Daftar dependensi Python
├── hasil_perbandingan_yolo.csv         # Hasil deteksi per foto (format CSV)
├── hasil_perbandingan_yolo.xlsx        # Hasil deteksi & ringkasan model (format Excel 2 sheet)
├── riwayat_log.txt                     # Log riwayat eksekusi program
├── yolo11n.pt                          # Bobot pretrained model YOLO11n (Nano)
├── yolo11s.pt                          # Bobot pretrained model YOLO11s (Small)
└── README.md                           # Dokumentasi proyek
```

---

## Panduan Instalasi & Menjalankan (Untuk Dosen / Penguji)

Pastikan **Python 3.10+** dan **Git** sudah terinstal di komputer.

### 1. Clone Repositori
```bash
git clone https://github.com/suryadinata42/computer_vision_310124023848.git
cd computer_vision_310124023848
```

### 2. Buat & Aktifkan Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(Jika PowerShell menolak aktivasi script, jalankan dulu: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`)*

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instal Dependensi
```bash
pip install -r requirements.txt
```
*(Atau instal paket intinya secara manual jika terdapat perbedaan versi OS:)*
```bash
pip install ultralytics customtkinter pillow pandas openpyxl
```

### 4. Jalankan Aplikasi
```bash
python deteksi.py
```
> **Catatan:** Bobot *pretrained* `yolo11n.pt` dan `yolo11s.pt` sudah tersedia di dalam repositori (dan juga dapat diunduh otomatis oleh `ultralytics` jika belum ada).

---

## Ringkasan Hasil Pengujian (`Conf >= 0.25`, 20 Foto)

| Model | Total Bird | Foto Terdeteksi | Conf Keseluruhan | Conf Dalam Sangkar | Conf Luar Sangkar | Rata-rata Waktu |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n (Nano)** | 15 | 13 / 20 (6/13 dalam, 7/7 luar) | 0.72 | 0.62 | 0.80 | **119.8 ms/foto** |
| **YOLO11s (Small)** | **22** | **18 / 20** (11/13 dalam, 7/7 luar) | 0.69 | 0.61 | 0.81 | 158.7 ms/foto |

* **Kecepatan:** `YOLO11n` lebih cepat sekitar ~24% dibanding `YOLO11s` (`119.8 ms` vs `158.7 ms` per foto).
* **Sensitivitas Deteksi (Dalam Sangkar):** `YOLO11s` unggul jauh dalam mendeteksi burung yang terhalang jeruji sangkar (berhasil mendeteksi pada **11/13** foto dalam sangkar, dibandingkan **6/13** pada `YOLO11n`).

---

## Penjelasan Kode (`deteksi.py`)

Penjelasan lengkap dan mendalam setiap blok kode tersedia di [skrip.md](skrip.md). Secara ringkas, alur kerjanya adalah:

1. **Bukti Eksekusi Otomatis (Baris Awal):**
   * Mencetak `NIM` dan stempel waktu (`datetime.now()`) di terminal sebelum GUI muncul, serta mencatat setiap aktivitas ke `riwayat_log.txt` melalui fungsi `tulis_log()`.
2. **Kategorisasi Dataset (`kategori_foto`):**
   * Mengelompokkan foto secara otomatis berdasarkan awalan nama file: `a1`–`a7` sebagai **Luar Sangkar**, sedangkan `310124023848_bukti_1`–`3` dan `s1`–`s10` sebagai **Dalam Sangkar**.
3. **Eksekusi *Multithreading* (`mulai_thread` & `jalankan_deteksi`):**
   * Proses inferensi dijalankan di *background thread* (`threading.Thread`) dengan pembaruan UI melalui `self.root.after(0, ...)` agar antarmuka GUI tidak membeku (*freeze*).
4. **Inferensi 2 Varian Model YOLO11 (`ultralytics`):**
   * Menjalankan `yolo11n.pt` dan `yolo11s.pt` dengan filter khusus kelas COCO `14` (`bird`), mengukur waktu inferensi dalam milidetik (`time.perf_counter()`), serta menyimpan foto beranotasi menggunakan `results[0].save(...)` ke `hasil_foto/yolo11n/` dan `hasil_foto/yolo11s/`.
5. **Perhitungan Rekap & Export Otomatis:**
   * Fungsi `hitung_rekap_kondisi()` menghitung rata-rata *confidence* keseluruhan, dalam sangkar, dan luar sangkar, lalu menampilkannya di **terminal**, **kartu statistik GUI**, serta mengekspornya otomatis ke **CSV** (`hasil_perbandingan_yolo.csv`) dan **Excel** (`hasil_perbandingan_yolo.xlsx` dengan 2 sheet: *Detail per Foto* dan *Ringkasan Model*).

---

## Panduan Antarmuka GUI

Aplikasi menggunakan **CustomTkinter (Light Mode)** dengan tata letak modern berbasis kartu (*card layout*):

1. **Panel Kontrol (Bagian Atas):**
   * **Folder Dataset & `Browse...`:** Default diarahkan ke folder `foto/`, dapat diganti ke folder gambar lain.
   * **Slider `Confidence` (0.10 – 0.90):** Mengatur ambang batas keyakinan deteksi (default: **`0.25`**).
   * **Checkbox Simpan Foto:** Menyimpan foto hasil deteksi beranotasi ke `hasil_foto/yolo11n/` dan `hasil_foto/yolo11s/`.
2. **Baris Tombol Aksi:**
   * **`▶ Jalankan Perbandingan`:** Memulai deteksi YOLO11n dilanjutkan YOLO11s pada seluruh foto di folder dataset, lengkap dengan *progress bar* dan status proses.
   * **`Export CSV` / `Export Excel`:** Menyimpan ulang tabel hasil ke lokasi file pilihan pengguna.
   * **`👁 Lihat Gambar`:** Membuka jendela *preview* besar (`CTkImage`) untuk baris foto yang sedang dipilih di tabel (bisa juga dengan **double-click** pada baris tabel).
   * **`🖼 Full YOLO11n` & `🖼 Full YOLO11s`:** Membuka jendela **galeri grid** 4 kolom (`CTkScrollableFrame`) yang menampilkan seluruh 20 foto hasil deteksi masing-masing model. Klik foto mana saja di galeri untuk memperbesar (*zoom*).
3. **Kartu Ringkasan Statistik:**
   * Dua kartu ringkas berdampingan (hijau untuk **YOLO11n**, biru untuk **YOLO11s**) yang menampilkan total burung terdeteksi, rata-rata *confidence* (keseluruhan, dalam sangkar, luar sangkar), serta rata-rata waktu proses (ms/foto).
4. **Tabel Hasil Deteksi:**
   * Menampilkan rincian per foto dan per model: `Nama File`, `Kategori`, `Model`, `Jumlah Bird`, `Rata-rata Confidence`, dan `Waktu (ms)`.
