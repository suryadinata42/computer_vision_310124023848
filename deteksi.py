from datetime import datetime

# 1. Identitas Mahasiswa & Waktu Eksekusi Otomatis
NIM = "310124023848"
WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
print("NIM  :", NIM)
print("Waktu:", WAKTU_MULAI)

import os
import time
import threading
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
import pandas as pd
from PIL import Image
from ultralytics import YOLO

# 2. Konfigurasi Folder, File Output, & Daftar Model
DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
FILE_CSV = "hasil_perbandingan_yolo.csv"
FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"
FILE_LOG = "riwayat_log.txt"

DAFTAR_MODEL = [
    ("yolo11n", "yolo11n.pt", "YOLO11n (Nano)"),
    ("yolo11s", "yolo11s.pt", "YOLO11s (Small)"),
]

MAP_FOLDER_MODEL = {
    "yolo11n": os.path.join(FOLDER_HASIL, "yolo11n"),
    "yolo11s": os.path.join(FOLDER_HASIL, "yolo11s"),
}


# 3. Fungsi Bantu (Logging, Kategori Foto, & Rekap Statistik)
def tulis_log(pesan):
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = f"[{waktu}] {pesan}\n"
    with open(FILE_LOG, "a", encoding="utf-8") as f:
        f.write(baris)
    print(baris, end="")


def kategori_foto(nama_file):
    if nama_file.lower().startswith("a"):
        return "Luar Sangkar"
    return "Dalam Sangkar"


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


# 4. Kelas Utama Aplikasi GUI
class AplikasiDeteksiBurung:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Perbandingan Deteksi Burung — YOLO11n vs YOLO11s (NIM: {NIM})")
        self.root.geometry("1080x720")
        self.root.minsize(920, 620)
        self.root.configure(fg_color="#F4F6F9")

        self.folder_foto = ctk.StringVar(value=DEFAULT_FOLDER_FOTO)
        self.conf_var = ctk.DoubleVar(value=0.20)
        self.simpan_gambar = ctk.BooleanVar(value=True)

        self.data_hasil = []
        self.ringkasan_model = []

        self.font_judul = ctk.CTkFont("Segoe UI", 17, "bold")
        self.font_bold = ctk.CTkFont("Segoe UI", 12, "bold")
        self.font_teks = ctk.CTkFont("Segoe UI", 12)

        self.buat_antarmuka()

    # Membangun seluruh komponen antarmuka GUI
    def buat_antarmuka(self):
        # Header judul & info waktu
        header = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=0, border_width=1, border_color="#E2E8F0")
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text=f"Bird Detection YOLO11n vs YOLO11s  (NIM {NIM})",
            font=self.font_judul,
            text_color="#0F172A",
        ).pack(side="left", padx=20, pady=14)
        ctk.CTkLabel(
            header,
            text=f"●  {WAKTU_MULAI}",
            font=self.font_bold,
            text_color="#2563EB",
        ).pack(side="right", padx=20, pady=14)

        # Panel kontrol input folder, confidence slider, & checkbox simpan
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

        # Baris tombol aksi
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
        ctk.CTkButton(
            baris_btn,
            text="Full YOLO11n",
            width=115,
            height=36,
            fg_color="#ECFDF5",
            hover_color="#D1FAE5",
            text_color="#047857",
            border_width=1,
            border_color="#A7F3D0",
            font=self.font_bold,
            command=lambda: self.buka_galeri_model("yolo11n"),
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            baris_btn,
            text="Full YOLO11s",
            width=115,
            height=36,
            fg_color="#EFF6FF",
            hover_color="#DBEAFE",
            text_color="#1D4ED8",
            border_width=1,
            border_color="#BFDBFE",
            font=self.font_bold,
            command=lambda: self.buka_galeri_model("yolo11s"),
        ).pack(side="left", padx=3)

        # Status & progress bar
        self.lbl_status = ctk.CTkLabel(self.root, text="Siap dijalankan.", anchor="w", text_color="#64748B", font=self.font_teks)
        self.lbl_status.pack(fill="x", padx=22, pady=(2, 4))
        self.progress = ctk.CTkProgressBar(self.root, height=8, corner_radius=4)
        self.progress.set(0.0)
        self.progress.pack(fill="x", padx=20, pady=(0, 10))

        # Kartu ringkasan statistik untuk YOLO11n dan YOLO11s
        baris_stat = ctk.CTkFrame(self.root, fg_color="transparent")
        baris_stat.pack(fill="x", padx=20, pady=(0, 10))
        baris_stat.columnconfigure(0, weight=1)
        baris_stat.columnconfigure(1, weight=1)

        self.kartu_stat = {
            "yolo11n": self.buat_kartu_stat(baris_stat, "YOLO11n  (Nano — Lebih Ringan & Cepat)", "#059669", 0),
            "yolo11s": self.buat_kartu_stat(baris_stat, "YOLO11s  (Small — Lebih Akurat)", "#2563EB", 1),
        }

        # Tabel hasil deteksi per foto (styling ringan agar menyatu dengan tema)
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

    def buat_kartu_stat(self, parent, judul, warna_judul, kolom):
        pad = (0, 6) if kolom == 0 else (6, 0)
        card = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
        card.grid(row=0, column=kolom, sticky="ew", padx=pad)

        ctk.CTkLabel(card, text=judul, anchor="w", font=self.font_bold, text_color=warna_judul).pack(fill="x", padx=14, pady=(8, 0))
        lbl_val = ctk.CTkLabel(card, text="—", anchor="w", font=self.font_judul, text_color="#0F172A")
        lbl_val.pack(fill="x", padx=14)
        lbl_sub = ctk.CTkLabel(card, text="Menunggu eksekusi...", anchor="w", font=self.font_teks, text_color="#64748B")
        lbl_sub.pack(fill="x", padx=14, pady=(0, 8))
        return lbl_val, lbl_sub

    # 5. Kontrol Input & Thread Deteksi
    def pilih_folder(self):
        folder = filedialog.askdirectory(title="Pilih Folder Berisi Foto Uji")
        if folder:
            self.folder_foto.set(folder)

    def mulai_thread(self):
        self.btn_jalan.configure(state="disabled", text="⏳  Memproses...")
        self.progress.set(0.0)
        self.lbl_status.configure(text="Menyiapkan model YOLO11...")
        threading.Thread(target=self.jalankan_deteksi, daemon=True).start()

    def jalankan_deteksi(self):
        folder = self.folder_foto.get()
        conf = round(self.conf_var.get(), 2)
        simpan = self.simpan_gambar.get()

        if not os.path.isdir(folder):
            self.root.after(0, lambda: messagebox.showerror("Error", f"Folder '{folder}' tidak ditemukan."))
            self.root.after(0, self.selesai_proses, "Folder tidak ditemukan.")
            return

        ekstensi = (".jpg", ".jpeg", ".png", ".webp")
        daftar_foto = sorted([f for f in os.listdir(folder) if f.lower().endswith(ekstensi)])
        if not daftar_foto:
            self.root.after(0, lambda: messagebox.showwarning("Kosong", "Tidak ada file gambar di folder tersebut."))
            self.root.after(0, self.selesai_proses, "Folder kosong.")
            return

        self.data_hasil = []
        self.ringkasan_model = []
        self.root.after(0, self.bersihkan_tabel)

        if simpan:
            for dir_simpan in MAP_FOLDER_MODEL.values():
                os.makedirs(dir_simpan, exist_ok=True)

        total_langkah = len(daftar_foto) * len(DAFTAR_MODEL)
        langkah = 0
        rekap_akhir = []

        tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")

        try:
            for kode_model, file_weight, label_tampil in DAFTAR_MODEL:
                self.root.after(0, lambda lt=label_tampil: self.lbl_status.configure(text=f"Memuat & menjalankan {lt}..."))
                model = YOLO(file_weight)
                dir_simpan = MAP_FOLDER_MODEL[kode_model]

                total_bird = 0
                total_ms = 0.0

                for i, nama_file in enumerate(daftar_foto, start=1):
                    self.root.after(
                        0,
                        lambda lt=label_tampil, idx=i, nf=nama_file: self.lbl_status.configure(
                            text=f"{lt} ({idx}/{len(daftar_foto)}): {nf}"
                        ),
                    )
                    path_foto = os.path.join(folder, nama_file)
                    kat = kategori_foto(nama_file)

                    # Inferensi model tanpa filter kelas agar semua objek terdeteksi pada gambar
                    t0 = time.perf_counter()
                    results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)
                    waktu_ms = (time.perf_counter() - t0) * 1000
                    total_ms += waktu_ms

                    if simpan:
                        results[0].save(filename=os.path.join(dir_simpan, nama_file))

                    # Hitung statistik khusus objek kelas 14 (bird)
                    bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]
                    jml_bird = len(bird_confs)
                    avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0
                    total_bird += jml_bird

                    self.data_hasil.append({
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
                    progres = langkah / total_langkah
                    self.root.after(0, self.tambah_baris_dan_progres, baris_ui, progres)
                    print(
                        f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> "
                        f"{jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms"
                    )

                # Hitung & tampilkan ringkasan untuk model saat ini
                rekap = hitung_rekap_kondisi(self.data_hasil, kode_model)
                rata_ms = total_ms / len(daftar_foto)
                rekap_akhir.append((label_tampil, rekap, rata_ms))

                self.ringkasan_model.append({
                    "Model": kode_model,
                    "Total Bird": total_bird,
                    "Rata-rata Conf Keseluruhan": round(rekap["all"][0], 2),
                    "Rata-rata Conf Dalam Sangkar": round(rekap["dalam"][0], 2),
                    "Rata-rata Conf Luar Sangkar": round(rekap["luar"][0], 2),
                    "Rata-rata Waktu (ms/foto)": round(rata_ms, 1),
                })

                lbl_val, lbl_sub = self.kartu_stat[kode_model]
                teks_val = f"{total_bird} bird  •  conf {rekap['all'][0]:.2f}"
                teks_sub = f"Dalam: {rekap['dalam'][0]:.2f} | Luar: {rekap['luar'][0]:.2f} | {rata_ms:.1f} ms/foto"
                self.root.after(0, lambda lv=lbl_val, ls=lbl_sub, tv=teks_val, ts=teks_sub: (
                    lv.configure(text=tv),
                    ls.configure(text=ts),
                ))
                tulis_log(
                    f"SELESAI {kode_model} | Total bird: {total_bird} | "
                    f"avg conf: {rekap['all'][0]:.2f} | {rata_ms:.1f} ms/foto"
                )

        except Exception as e:
            tulis_log(f"ERROR EKSEKUSI: {e}")
            self.root.after(0, lambda err=e: messagebox.showerror("Error", f"Terjadi kesalahan saat deteksi:\n{err}"))
            self.root.after(0, self.selesai_proses, f"Error: {e}")
            return

        # Cetak ringkasan akhir di terminal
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

        # Auto-export CSV & Excel
        self.simpan_csv(FILE_CSV)
        self.simpan_excel(FILE_EXCEL)
        print(f"Hasil tersimpan di {FOLDER_HASIL}/ (yolo11n & yolo11s), {FILE_CSV}, dan {FILE_EXCEL}\n")
        self.root.after(0, self.selesai_proses, f"Selesai! Tersimpan di '{FOLDER_HASIL}/', {FILE_CSV} & {FILE_EXCEL}")

    def bersihkan_tabel(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def tambah_baris_dan_progres(self, baris_ui, progres):
        self.tree.insert("", "end", values=baris_ui)
        self.progress.set(progres)

    def selesai_proses(self, pesan):
        self.lbl_status.configure(text=pesan)
        self.btn_jalan.configure(state="normal", text="▶  Jalankan Perbandingan")

    # 6. Preview Gambar & Galeri Model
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

    def buka_preview_gambar(self, event=None):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Pilih Foto", "Pilih salah satu baris di tabel terlebih dahulu.")
            return

        nama_file, kat, model_name, jml_bird, avg_conf, waktu_ms = self.tree.item(selected[0], "values")
        path_gambar = os.path.join(MAP_FOLDER_MODEL.get(model_name, ""), nama_file)

        if not os.path.exists(path_gambar):
            messagebox.showwarning("Tidak Ditemukan", f"File hasil tidak ditemukan:\n{path_gambar}")
            return

        info = f"{nama_file} ({kat})  •  {model_name}  •  {jml_bird} bird  •  Conf: {avg_conf}  •  {waktu_ms} ms"
        self.tampilkan_gambar(self.root, f"Preview — {nama_file} [{model_name}]", info, path_gambar)

    def buka_galeri_model(self, model_name):
        folder_pred = MAP_FOLDER_MODEL.get(model_name, "")
        if not os.path.isdir(folder_pred):
            messagebox.showwarning("Folder Belum Ada", f"Folder '{folder_pred}' belum tersedia.")
            return

        ekstensi = (".jpg", ".jpeg", ".png", ".webp")
        daftar_file = sorted([f for f in os.listdir(folder_pred) if f.lower().endswith(ekstensi)])
        if not daftar_file:
            messagebox.showinfo("Kosong", f"Tidak ada gambar di folder {folder_pred}.")
            return

        info_map = {(r["Nama File"], r["Model"]): r for r in self.data_hasil}

        win = ctk.CTkToplevel(self.root)
        win.title(f"Galeri — {model_name} ({len(daftar_file)} foto)")
        win.geometry("1060x700")
        win.configure(fg_color="#F4F6F9")
        win.after(100, win.lift)

        ctk.CTkLabel(
            win,
            text=f"Galeri {model_name} ({len(daftar_file)} foto)  —  Klik foto untuk memperbesar",
            font=self.font_bold,
            text_color="#0F172A",
        ).pack(pady=10)

        grid_frame = ctk.CTkScrollableFrame(win, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for c in range(4):
            grid_frame.columnconfigure(c, weight=1)

        win.thumbs = []
        for idx, nama_file in enumerate(daftar_file):
            path_img = os.path.join(folder_pred, nama_file)
            r, c = divmod(idx, 4)

            card = ctk.CTkFrame(grid_frame, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
            card.grid(row=r, column=c, padx=6, pady=6, sticky="n")

            img = Image.open(path_img)
            img.thumbnail((220, 170), Image.Resampling.LANCZOS)
            thumb_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            win.thumbs.append(thumb_ctk)

            lbl_img = ctk.CTkLabel(card, text="", image=thumb_ctk)
            lbl_img.pack(padx=8, pady=(8, 4))

            row_data = info_map.get((nama_file, model_name))
            sub = f"{row_data['Jumlah Bird']} bird • conf {row_data['Rata-rata Confidence']}" if row_data else "Klik untuk zoom"
            lbl_nama = ctk.CTkLabel(card, text=nama_file, font=self.font_bold, text_color="#0F172A", wraplength=210)
            lbl_nama.pack(padx=8)
            lbl_sub = ctk.CTkLabel(card, text=sub, font=self.font_teks, text_color="#64748B")
            lbl_sub.pack(padx=8, pady=(0, 8))

            info_zoom = f"{nama_file}  •  {model_name}"
            if row_data:
                info_zoom += f"  •  {row_data['Jumlah Bird']} bird  •  Conf: {row_data['Rata-rata Confidence']}  •  {row_data['Waktu (ms)']} ms"

            for w in (card, lbl_img, lbl_nama, lbl_sub):
                w.bind(
                    "<Button-1>",
                    lambda e, p=path_img, nf=nama_file, iz=info_zoom: self.tampilkan_gambar(
                        win, f"Zoom — {nf} [{model_name}]", iz, p
                    ),
                )

    # 7. Export CSV & Excel
    def simpan_csv(self, path_csv):
        pd.DataFrame(self.data_hasil).to_csv(path_csv, index=False, encoding="utf-8")
        tulis_log(f"EXPORT CSV | Tersimpan: {path_csv}")

    def simpan_excel(self, path_excel):
        with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:
            pd.DataFrame(self.data_hasil).to_excel(writer, sheet_name="Detail per Foto", index=False)
            pd.DataFrame(self.ringkasan_model).to_excel(writer, sheet_name="Ringkasan Model", index=False)
        tulis_log(f"EXPORT EXCEL | Tersimpan: {path_excel}")

    def export_csv(self):
        if not self.data_hasil:
            messagebox.showinfo("Info", "Belum ada hasil deteksi.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile=FILE_CSV)
        if path:
            self.simpan_csv(path)
            messagebox.showinfo("Berhasil", f"CSV berhasil disimpan ke:\n{path}")

    def export_excel(self):
        if not self.data_hasil:
            messagebox.showinfo("Info", "Belum ada hasil deteksi.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel file", "*.xlsx")], initialfile=FILE_EXCEL)
        if path:
            self.simpan_excel(path)
            messagebox.showinfo("Berhasil", f"Excel berhasil disimpan ke:\n{path}")


# 8. Entry Point Program
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = AplikasiDeteksiBurung(root)
    root.mainloop()
