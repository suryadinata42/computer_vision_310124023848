# Deteksi Burung dalam Sangkar: Perbandingan YOLO11n vs YOLO11s

Proyek ini dibuat untuk memenuhi tugas mata kuliah **Computer Vision — Studi Kasus 19 (Burung di Dalam Sangkar)** dengan target deteksi objek burung (`bird`).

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
├── bukti/
│   ├── kendala/                        # Dokumentasi kendala & solusi saat pengujian
│   └── sumber_foto.txt                 # Daftar sumber foto dataset dari internet
├── foto/                               # 20 foto uji (3 bukti NIM, 10 dalam sangkar, 7 luar sangkar)
├── hasil_foto/
│   ├── yolo11n/                        # Foto beranotasi hasil deteksi YOLO11n
│   └── yolo11s/                        # Foto beranotasi hasil deteksi YOLO11s
├── deteksi.py                          # Kode utama aplikasi GUI & komparasi model
├── skrip.md                            # Dokumentasi penjelasan kode deteksi.py
├── jurnal_cv_310124023848.pdf          # Laporan/jurnal hasil praktikum
├── requirements.txt                    # Daftar dependensi Python
├── hasil_perbandingan_yolo.csv         # Hasil deteksi per foto (format CSV)
├── hasil_perbandingan_yolo.xlsx        # Hasil deteksi & ringkasan model (Excel 2 sheet)
├── riwayat_log.txt                     # Log riwayat eksekusi program
├── yolo11n.pt                          # Bobot pretrained model YOLO11n (Nano)
├── yolo11s.pt                          # Bobot pretrained model YOLO11s (Small)
└── README.md                           # Dokumentasi proyek
```

---

## Panduan Instalasi & Virtual Environment

Pastikan **Python 3.10+** dan **Git** sudah terinstal di komputer.

### 1. Clone Repositori
```bash
git clone https://github.com/suryadinata42/computer_vision_310124023848.git
cd computer_vision_310124023848
```

### 2. Buat & Aktifkan Virtual Environment (`venv`)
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

---

## Panduan Menjalankan Aplikasi / Kode

### 1. Jalankan Program
Pastikan virtual environment (`.venv`) sudah aktif, lalu jalankan perintah:
```bash
python deteksi.py
```
Saat program dijalankan, terminal akan langsung mencetak `NIM` dan `Waktu` secara otomatis, kemudian jendela aplikasi GUI akan terbuka.

> **Catatan:** Bobot *pretrained* `yolo11n.pt` dan `yolo11s.pt` sudah tersedia di dalam repositori (dan akan diunduh otomatis oleh `ultralytics` jika belum ada).

### 2. Langkah Penggunaan di Aplikasi GUI
1. **Pilih Folder Dataset:** Secara default diarahkan ke folder `foto/`. Klik tombol **`Browse...`** jika ingin menguji folder foto lain.
2. **Atur Confidence Threshold:** Geser slider **`Confidence`** pada rentang `0.10 – 0.90` (default **`0.20`**).
3. **Opsi Simpan Foto:** Biarkan kotak centang simpan foto aktif agar seluruh gambar hasil deteksi tersimpan ke `hasil_foto/yolo11n/` dan `hasil_foto/yolo11s/`.
4. **Jalankan Deteksi:** Klik tombol **`▶ Jalankan Perbandingan`**.
   * Proses berjalan di latar belakang (*background thread*) dengan *progress bar* dan status per foto.
   * Kartu ringkasan statistik **YOLO11n** dan **YOLO11s** serta tabel hasil per foto akan terisi otomatis.
5. **Melihat Hasil Deteksi Visual:**
   * **`Lihat Gambar`** (atau **double-click** baris di tabel): Membuka jendela *preview* 1 foto beranotasi beserta informasi deteksinya.
   * **`Full YOLO11n`** / **`Full YOLO11s`**: Membuka galeri seluruh foto hasil deteksi masing-masing model (klik foto mana saja untuk memperbesar/*zoom*).
6. **Ekspor & Output Otomatis:**
   * Setelah proses selesai, hasil otomatis tersimpan ke `hasil_perbandingan_yolo.csv`, `hasil_perbandingan_yolo.xlsx` (sheet *Detail per Foto* & *Ringkasan Model*), dan `riwayat_log.txt`, serta ringkasan lengkap dicetak di terminal.
   * Gunakan tombol **`Export CSV`** atau **`Export Excel`** jika ingin menyimpan salinan file ke folder lain.
