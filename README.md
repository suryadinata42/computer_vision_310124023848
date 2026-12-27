# Deteksi Burung dalam Sangkar: Perbandingan YOLO11s vs Faster R-CNN (ResNet-50)

Proyek ini dibuat untuk memenuhi tugas mata kuliah **Computer Vision — Studi Kasus 19 (Burung di Dalam Sangkar)** dengan target deteksi kelas COCO `bird`.

Aplikasi berbasis desktop (**Python + Tkinter**) ini membandingkan dua arsitektur *object detection* secara langsung — **YOLO11s** (*one-stage detector*) dan **Faster R-CNN ResNet-50 FPN** (*two-stage detector*) — terhadap 20 foto uji (13 foto dalam sangkar dan 7 foto luar sangkar).

## Identitas Mahasiswa
* **Nama:** Ripa Mei Sandi Suryadinata
* **NIM:** `310124023848`
* **Program Studi:** Teknik Informatika (TI)
* **Studi Kasus:** 19 — Burung di Dalam Sangkar

---

## Struktur Repositori
```text
computer_vision_310124023848/
├── bukti/                                # Screenshot terminal & bukti eksekusi
├── foto/                                 # 20 foto uji (3 bukti NIM, 10 dalam sangkar, 7 luar sangkar)
├── hasil_foto/
│   ├── yolo/                             # Foto beranotasi hasil deteksi YOLO11s
│   └── faster_cnn/                       # Foto beranotasi hasil deteksi Faster R-CNN ResNet-50
├── deteksi.py                            # Kode utama aplikasi GUI & komparasi model
├── requirements.txt                      # Daftar dependensi Python
├── hasil_perbandingan_arsitektur.csv     # Hasil deteksi per foto (format CSV)
├── hasil_perbandingan_arsitektur.xlsx    # Hasil deteksi & ringkasan model (format Excel)
├── riwayat_log.txt                       # Log riwayat eksekusi program
├── sumber_foto.txt                       # Daftar URL sumber 17 foto dari internet
├── yolo11s.pt                            # Bobot pretrained model YOLO11s
└── README.md                             # Dokumentasi proyek
```

---

## Panduan Instalasi & Menjalankan (Untuk Dosen / Penguji)

Pastikan **Python 3.10+** dan **Git** sudah terinstal di komputer.

### 1. Clone Repositori
```bash
git clone [https://github.com/suryadinata42/computer_vision_310124023848.git](https://github.com/suryadinata42/computer_vision_310124023848.git)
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
*(Atau instal paket intinya secara manual jika terdapat perbedaan versi OS/PyTorch:)*
```bash
pip install ultralytics torch torchvision pillow pandas openpyxl
```

### 4. Jalankan Aplikasi
```bash
python deteksi.py
```
> **Catatan:** Saat pertama kali dijalankan, `torchvision` akan mengunduh bobot *pretrained* `Faster R-CNN ResNet-50 FPN` (±160 MB) secara otomatis. Bobot `yolo11s.pt` sudah tersedia di dalam repositori.

---

## Penjelasan Kode (`deteksi.py`)

Program utama ditulis dalam satu file modular (`deteksi.py`) dengan alur kerja sebagai berikut:

1. **Bukti Eksekusi Otomatis (Baris Awal):**
   * Mencetak `NIM` dan stempel waktu (`datetime.now()`) di terminal saat aplikasi dibuka, serta mencatat setiap aktivitas ke `riwayat_log.txt` melalui fungsi `tulis_log()`.
2. **Kategorisasi Dataset (`kategori_foto`):**
   * Mengelompokkan foto secara otomatis berdasarkan awalan nama file: `a1`–`a7` sebagai **Luar Sangkar**, sedangkan `310124023848_bukti_1`–`3` dan `s1`–`s10` sebagai **Dalam Sangkar**.
3. **Eksekusi *Multithreading* (`mulai_thread` & `jalankan_deteksi`):**
   * Proses inferensi dijalankan di *background thread* (`threading.Thread`) agar antarmuka GUI tidak membeku (*freeze*) saat memproses 20 gambar secara berurutan.
4. **Inferensi 2 Arsitektur Berbeda:**
   * **YOLO11s (`ultralytics`):** Memfilter khusus kelas COCO `14` (`bird`), mengukur waktu inferensi dalam milidetik (`time.perf_counter()`), dan menyimpan gambar beranotasi ke `hasil_foto/yolo/`.
   * **Faster R-CNN ResNet-50 FPN (`torchvision`):** Menggunakan bobot `FasterRCNN_ResNet50_FPN_Weights.DEFAULT`, memfilter kelas COCO Torchvision `16` (`bird`) sesuai *threshold confidence*, menggambar *bounding box* dan label secara manual menggunakan `Pillow` (`gambar_anotasi_rcnn`), lalu menyimpan hasilnya ke `hasil_foto/faster_cnn/`.
5. **Perhitungan Rekap & Export Otomatis:**
   * Fungsi `hitung_rekap_kondisi()` menghitung rata-rata *confidence* keseluruhan, dalam sangkar, dan luar sangkar untuk kedua model, lalu menampilkannya di **terminal**, **kartu statistik GUI**, serta mengekspornya otomatis ke **CSV** (`hasil_perbandingan_arsitektur.csv`) dan **Excel** (`hasil_perbandingan_arsitektur.xlsx` dengan 2 sheet: *Detail per Foto* dan *Ringkasan Model*).

---

## Panduan Antarmuka GUI

Aplikasi menggunakan **Tkinter** dengan tata letak berbasis kartu (*card layout*) agar mudah dioperasikan:

1. **Panel Kontrol (Bagian Atas):**
   * **Folder Dataset & `Browse...`:** Default diarahkan ke folder `foto/`, bisa diganti ke folder gambar lain jika ingin menguji dataset tambahan.
   * **Slider `Confidence` (0.10 – 0.90):** Mengatur ambang batas keyakinan deteksi (default eksperimen: **`0.25`**).
   * **Checkbox Simpan Foto:** Jika dicentang, seluruh foto hasil deteksi beranotasi disimpan ke `hasil_foto/yolo/` dan `hasil_foto/faster_cnn/`.
2. **Baris Tombol Aksi:**
   * **`▶ Jalankan Perbandingan`:** Memulai deteksi YOLO11s dilanjutkan Faster R-CNN pada seluruh foto di folder dataset, lengkap dengan *progress bar* dan status proses.
   * **`Export CSV` / `Export Excel`:** Menyimpan ulang tabel hasil ke lokasi file pilihan pengguna.
   * **`👁 Lihat Gambar`:** Membuka jendela *preview* besar (beserta kotak prediksi & skor *confidence*) untuk baris foto yang sedang dipilih di tabel. Bisa juga diakses dengan **double-click** pada baris tabel.
   * **`🖼 Full YOLO11s` & `🖼 Full Faster R-CNN`:** Membuka jendela **galeri grid** (4 kolom, bisa di-*scroll*) yang menampilkan seluruh 20 foto hasil deteksi masing-masing model sekaligus. Klik foto mana saja di galeri untuk memperbesar (*zoom*).
3. **Kartu Ringkasan Statistik:**
   * Dua kartu berdampingan (hijau untuk **YOLO11s**, biru untuk **Faster R-CNN**) yang langsung menampilkan total burung terdeteksi, rata-rata *confidence* (keseluruhan, dalam sangkar, luar sangkar), serta rata-rata waktu proses (ms/foto).
4. **Tabel Hasil Deteksi:**
   * Menampilkan rincian per foto dan per model: `Nama File`, `Kondisi`, `Arsitektur / Model`, `Jumlah Bird`, `Rata-rata Confidence`, dan `Waktu (ms)`.

---

## Ringkasan Hasil Eksperimen (`Conf = 0.25`)

| Kondisi Uji | Jumlah Foto | YOLO11s (Terdeteksi) | Avg Conf YOLO11s | Faster R-CNN (Terdeteksi) | Avg Conf Faster R-CNN |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dalam Sangkar** (`bukti_1–3`, `s1–s10`) | 13 | 11 / 13 | 0.63 | 13 / 13 | 0.74 |
| **Luar Sangkar** (`a1–a7`) | 7 | 7 / 7 | 0.80 | 7 / 7 | 0.81 |
| **Total / Rata-rata** | **20** | **18 / 20** (22 bird) | **0.66** (~214 ms/foto) | **20 / 20** (46 bird) | **~0.76** (~2.183 ms/foto) |

* **YOLO11s (*one-stage*):** ~10× lebih cepat dan lebih minim *false positive*, namun melewatkan 2 foto sangkar dengan jeruji rapat/gelap (`s1.jpg` dan `s10.jpg`).
* **Faster R-CNN ResNet-50 (*two-stage*):** Berhasil mendeteksi burung di seluruh 20 foto (*recall* tinggi), namun jauh lebih lambat dan mengalami *over-detection* (*false positive*) pada tekstur jeruji di `Conf = 0.25`.

---

## Lampiran & Tautan
* **Jurnal Tulis Tangan (PDF):** `jurnal_310124023848.pdf`
* **Video Presentasi (YouTube):** `<MASUKKAN-LINK-YOUTUBE-UNLISTED-KAMU>`