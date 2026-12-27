from datetime import datetime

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


class AplikasiDeteksiBurung:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Perbandingan Deteksi Burung — YOLO11n vs YOLO11s (NIM: {NIM})")
        self.root.geometry("1120x760")
        self.root.minsize(960, 640)
        self.root.configure(fg_color="#F3F4F6")

        self.folder_foto = ctk.StringVar(value=DEFAULT_FOLDER_FOTO)
        self.conf_var = ctk.DoubleVar(value=0.25)
        self.simpan_gambar = ctk.BooleanVar(value=True)
        self.progress_var = ctk.DoubleVar(value=0.0)

        self.data_hasil = []
        self.ringkasan_model = []

        self.siapkan_style_tabel()
        self.buat_antarmuka()

    def siapkan_style_tabel(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Modern.Treeview",
            background="#FFFFFF",
            foreground="#1F2937",
            fieldbackground="#FFFFFF",
            rowheight=32,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F9FAFB",
            foreground="#374151",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            borderwidth=0,
            padding=(10, 10),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1D4ED8")],
        )
        style.map(
            "Modern.Treeview.Heading",
            background=[("active", "#F3F4F6")],
        )

    def buat_antarmuka(self):
        header = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=0, height=78)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=28)

        kiri_hdr = ctk.CTkFrame(header_inner, fg_color="transparent")
        kiri_hdr.pack(side="left", pady=14)
        ctk.CTkLabel(
            kiri_hdr,
            text="Bird Detection Benchmark",
            text_color="#111827",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
        ).pack(anchor="w")
        ctk.CTkLabel(
            kiri_hdr,
            text=f"Studi Kasus 19: Deteksi Burung di Dalam Sangkar  •  YOLO11n vs YOLO11s  •  NIM {NIM}",
            text_color="#6B7280",
            font=ctk.CTkFont(family="Segoe UI", size=12),
        ).pack(anchor="w")

        kanan_hdr = ctk.CTkFrame(header_inner, fg_color="transparent")
        kanan_hdr.pack(side="right", pady=20)
        badge_waktu = ctk.CTkFrame(
            kanan_hdr,
            fg_color="#EFF6FF",
            border_color="#BFDBFE",
            border_width=1,
            corner_radius=8,
        )
        badge_waktu.pack()
        ctk.CTkLabel(
            badge_waktu,
            text=f"●  {WAKTU_MULAI}",
            text_color="#1D4ED8",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        ).pack(padx=12, pady=5)

        ctk.CTkFrame(self.root, fg_color="#E5E7EB", height=1, corner_radius=0).pack(fill="x")

        body = ctk.CTkFrame(self.root, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=18)

        card_ctrl = ctk.CTkFrame(
            body,
            fg_color="#FFFFFF",
            border_color="#E5E7EB",
            border_width=1,
            corner_radius=12,
        )
        card_ctrl.pack(fill="x", pady=(0, 14))

        baris_folder = ctk.CTkFrame(card_ctrl, fg_color="transparent")
        baris_folder.pack(fill="x", padx=20, pady=(16, 12))

        ctk.CTkLabel(
            baris_folder,
            text="Folder Dataset",
            text_color="#374151",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            width=120,
            anchor="w",
        ).pack(side="left")
        ctk.CTkEntry(
            baris_folder,
            textvariable=self.folder_foto,
            fg_color="#F9FAFB",
            text_color="#111827",
            border_color="#D1D5DB",
            border_width=1,
            corner_radius=8,
            height=34,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(
            baris_folder,
            text="Browse...",
            command=self.pilih_folder,
            fg_color="#F3F4F6",
            hover_color="#E5E7EB",
            text_color="#374151",
            border_color="#D1D5DB",
            border_width=1,
            corner_radius=8,
            height=34,
            width=100,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        ).pack(side="left")

        baris_opsi = ctk.CTkFrame(card_ctrl, fg_color="transparent")
        baris_opsi.pack(fill="x", padx=20, pady=(0, 16))

        ctk.CTkLabel(
            baris_opsi,
            text="Confidence",
            text_color="#374151",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            width=120,
            anchor="w",
        ).pack(side="left")
        ctk.CTkSlider(
            baris_opsi,
            from_=0.10,
            to=0.90,
            number_of_steps=80,
            variable=self.conf_var,
            orientation="horizontal",
            width=200,
            progress_color="#2563EB",
            button_color="#2563EB",
            button_hover_color="#1D4ED8",
            command=lambda v: self.lbl_conf.configure(text=f"{float(v):.2f}"),
        ).pack(side="left")
        self.lbl_conf = ctk.CTkLabel(
            baris_opsi,
            text=f"{self.conf_var.get():.2f}",
            fg_color="#EFF6FF",
            text_color="#1D4ED8",
            corner_radius=6,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            width=52,
            height=26,
        )
        self.lbl_conf.pack(side="left", padx=(10, 22))

        ctk.CTkCheckBox(
            baris_opsi,
            text="Simpan foto hasil ke hasil_foto/yolo11n & hasil_foto/yolo11s",
            variable=self.simpan_gambar,
            text_color="#374151",
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            border_color="#9CA3AF",
            checkmark_color="#FFFFFF",
            corner_radius=6,
            checkbox_width=20,
            checkbox_height=20,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        ).pack(side="left")

        baris_btn = ctk.CTkFrame(body, fg_color="transparent")
        baris_btn.pack(fill="x", pady=(0, 12))

        self.btn_jalan = ctk.CTkButton(
            baris_btn,
            text="▶   Jalankan Perbandingan",
            command=self.mulai_thread,
            fg_color="#111827",
            hover_color="#374151",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_jalan.pack(side="left", padx=(0, 8))

        self.btn_csv = ctk.CTkButton(
            baris_btn,
            text="Export CSV",
            command=self.export_csv,
            fg_color="#FFFFFF",
            hover_color="#F9FAFB",
            text_color="#374151",
            border_color="#D1D5DB",
            border_width=1,
            corner_radius=8,
            height=38,
            width=105,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_csv.pack(side="left", padx=(0, 6))

        self.btn_excel = ctk.CTkButton(
            baris_btn,
            text="Export Excel",
            command=self.export_excel,
            fg_color="#FFFFFF",
            hover_color="#ECFDF5",
            text_color="#059669",
            border_color="#A7F3D0",
            border_width=1,
            corner_radius=8,
            height=38,
            width=110,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_excel.pack(side="left", padx=(0, 12))

        self.btn_preview = ctk.CTkButton(
            baris_btn,
            text="👁  Lihat Gambar",
            command=lambda: self.buka_preview_gambar(None),
            fg_color="#FFFFFF",
            hover_color="#EFF6FF",
            text_color="#1D4ED8",
            border_color="#BFDBFE",
            border_width=1,
            corner_radius=8,
            height=38,
            width=130,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_preview.pack(side="left", padx=(0, 6))

        self.btn_galeri_n = ctk.CTkButton(
            baris_btn,
            text="🖼  Full YOLO11n",
            command=lambda: self.buka_galeri_model("yolo11n"),
            fg_color="#FFFFFF",
            hover_color="#ECFDF5",
            text_color="#059669",
            border_color="#A7F3D0",
            border_width=1,
            corner_radius=8,
            height=38,
            width=130,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_galeri_n.pack(side="left", padx=(0, 6))

        self.btn_galeri_s = ctk.CTkButton(
            baris_btn,
            text="🖼  Full YOLO11s",
            command=lambda: self.buka_galeri_model("yolo11s"),
            fg_color="#FFFFFF",
            hover_color="#EFF6FF",
            text_color="#2563EB",
            border_color="#BFDBFE",
            border_width=1,
            corner_radius=8,
            height=38,
            width=130,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            cursor="hand2",
        )
        self.btn_galeri_s.pack(side="left", padx=(0, 12))

        baris_status = ctk.CTkFrame(body, fg_color="transparent")
        baris_status.pack(fill="x", pady=(0, 12))
        self.lbl_status = ctk.CTkLabel(
            baris_status,
            text="Siap dijalankan.",
            text_color="#6B7280",
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.lbl_status.pack(anchor="w", pady=(0, 6))
        self.progress = ctk.CTkProgressBar(
            baris_status,
            height=10,
            corner_radius=5,
            fg_color="#E5E7EB",
            progress_color="#2563EB",
        )
        self.progress.set(0.0)
        self.progress.pack(fill="x")

        baris_stat = ctk.CTkFrame(body, fg_color="transparent", height=0)
        baris_stat.pack(fill="x", pady=(0, 10))
        baris_stat.columnconfigure(0, weight=1)
        baris_stat.columnconfigure(1, weight=1)

        self.kartu_stat = {}
        self.kartu_stat["yolo11n"] = self.buat_kartu_stat(
            baris_stat, "YOLO11n  (Nano — Lebih Ringan & Cepat)", "#059669", 0
        )
        self.kartu_stat["yolo11s"] = self.buat_kartu_stat(
            baris_stat, "YOLO11s  (Small — Lebih Akurat)", "#2563EB", 1
        )

        ctk.CTkLabel(
            body,
            text="💡 Pilih baris di tabel lalu klik 'Lihat Gambar' (atau double-click) untuk melihat hasil deteksi. Klik 'Full YOLO11n' / 'Full YOLO11s' untuk galeri lengkap.",
            text_color="#6B7280",
            font=ctk.CTkFont(family="Segoe UI", size=11, slant="italic"),
        ).pack(anchor="w", pady=(0, 6))

        card_tabel = ctk.CTkFrame(
            body,
            fg_color="#FFFFFF",
            border_color="#E5E7EB",
            border_width=1,
            corner_radius=12,
        )
        card_tabel.pack(fill="both", expand=True)

        tabel_inner = ctk.CTkFrame(card_tabel, fg_color="transparent")
        tabel_inner.pack(fill="both", expand=True, padx=6, pady=6)

        kolom = ("file", "kategori", "model", "jumlah_bird", "avg_conf", "waktu_ms")
        self.tree = ttk.Treeview(tabel_inner, columns=kolom, show="headings", style="Modern.Treeview")
        self.tree.heading("file", text="Nama File")
        self.tree.heading("kategori", text="Kategori")
        self.tree.heading("model", text="Model")
        self.tree.heading("jumlah_bird", text="Jumlah Bird")
        self.tree.heading("avg_conf", text="Rata-rata Confidence")
        self.tree.heading("waktu_ms", text="Waktu (ms)")

        self.tree.column("file", width=260, anchor="w")
        self.tree.column("kategori", width=130, anchor="center")
        self.tree.column("model", width=140, anchor="center")
        self.tree.column("jumlah_bird", width=105, anchor="center")
        self.tree.column("avg_conf", width=150, anchor="center")
        self.tree.column("waktu_ms", width=110, anchor="center")

        self.tree.tag_configure("genap", background="#FFFFFF")
        self.tree.tag_configure("ganjil", background="#F9FAFB")

        scroll = ctk.CTkScrollbar(tabel_inner, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y", padx=(4, 0))
        self.tree.bind("<Double-1>", self.buka_preview_gambar)

    def buat_kartu_stat(self, parent, judul, warna_aksen, kolom):
        pad = (0, 6) if kolom == 0 else (6, 0)
        card = ctk.CTkFrame(
            parent,
            fg_color="#FFFFFF",
            border_color="#E5E7EB",
            border_width=1,
            corner_radius=10,
            height=0,
        )
        card.grid(row=0, column=kolom, sticky="ew", padx=pad)

        aksen = ctk.CTkFrame(card, fg_color=warna_aksen, width=4, height=44, corner_radius=2)
        aksen.pack(side="left", fill="y", padx=(8, 0), pady=8)

        isi = ctk.CTkFrame(card, fg_color="transparent", height=0)
        isi.pack(side="left", fill="both", expand=True, padx=12, pady=8)

        ctk.CTkLabel(
            isi,
            text=judul,
            text_color="#6B7280",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
        ).pack(anchor="w")
        lbl_val = ctk.CTkLabel(
            isi,
            text="—",
            text_color="#111827",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
        )
        lbl_val.pack(anchor="w")
        lbl_sub = ctk.CTkLabel(
            isi,
            text="Menunggu eksekusi...",
            text_color="#9CA3AF",
            font=ctk.CTkFont(family="Segoe UI", size=10),
        )
        lbl_sub.pack(anchor="w")
        return lbl_val, lbl_sub

    def pilih_folder(self):
        folder = filedialog.askdirectory(title="Pilih Folder Berisi Foto Uji")
        if folder:
            self.folder_foto.set(folder)

    def mulai_thread(self):
        self.btn_jalan.configure(state="disabled", text="⏳  Memproses...")
        self.progress_var.set(0.0)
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
        self.root.after(0, lambda: [self.tree.delete(i) for i in self.tree.get_children()])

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

                    t0 = time.perf_counter()
                    results = model.predict(
                        source=path_foto,
                        conf=conf,
                        classes=[KELAS_BIRD_COCO],
                        save=False,
                        verbose=False,
                    )
                    waktu_ms = (time.perf_counter() - t0) * 1000
                    total_ms += waktu_ms

                    if simpan:
                        results[0].save(filename=os.path.join(dir_simpan, nama_file))

                    bird_confs = [float(b.conf[0]) for b in results[0].boxes]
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
                    tag = "genap" if langkah % 2 == 0 else "ganjil"
                    baris_ui = (
                        nama_file,
                        kat,
                        kode_model,
                        jml_bird,
                        f"{avg_conf:.2f}" if jml_bird > 0 else "-",
                        f"{waktu_ms:.1f}",
                    )
                    pct = (langkah / total_langkah) * 100
                    self.root.after(
                        0,
                        lambda b=baris_ui, t=tag, p=pct: (
                            self.tree.insert("", "end", values=b, tags=(t,)),
                            self.progress_var.set(p),
                            self.progress.set(p / 100.0),
                        ),
                    )
                    print(
                        f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> "
                        f"{jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms"
                    )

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
                self.root.after(
                    0,
                    lambda lv=lbl_val, ls=lbl_sub, tb=total_bird, r=rekap, rm=rata_ms: (
                        lv.configure(text=f"{tb} bird  •  conf {r['all'][0]:.2f}"),
                        ls.configure(
                            text=f"Dalam: {r['dalam'][0]:.2f} | Luar: {r['luar'][0]:.2f} | {rm:.1f} ms/foto"
                        ),
                    ),
                )
                tulis_log(
                    f"SELESAI {kode_model} | Total bird: {total_bird} | "
                    f"avg conf: {rekap['all'][0]:.2f} | {rata_ms:.1f} ms/foto"
                )

        except Exception as e:
            tulis_log(f"ERROR EKSEKUSI: {e}")
            self.root.after(0, lambda err=e: messagebox.showerror("Error", f"Terjadi kesalahan saat deteksi:\n{err}"))
            self.root.after(0, self.selesai_proses, f"Error: {e}")
            return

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

        self.simpan_csv(FILE_CSV)
        self.simpan_excel(FILE_EXCEL)
        print(f"Hasil tersimpan di {FOLDER_HASIL}/ (yolo11n & yolo11s), {FILE_CSV}, dan {FILE_EXCEL}\n")
        self.root.after(0, self.selesai_proses, f"Selesai! Tersimpan di '{FOLDER_HASIL}/', {FILE_CSV} & {FILE_EXCEL}")

    def selesai_proses(self, pesan):
        self.lbl_status.configure(text=pesan)
        self.btn_jalan.configure(state="normal", text="▶   Jalankan Perbandingan")

    def buka_preview_gambar(self, event=None):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo(
                "Pilih Foto Terlebih Dahulu",
                "Silakan klik salah satu baris pada tabel hasil terlebih dahulu, lalu tekan 'Lihat Gambar'.",
            )
            return

        nama_file, kat, model_name, jml_bird, avg_conf, waktu_ms = self.tree.item(selected[0], "values")
        path_gambar = os.path.join(MAP_FOLDER_MODEL.get(model_name, ""), nama_file)

        if not os.path.exists(path_gambar):
            messagebox.showwarning(
                "Gambar Tidak Ditemukan",
                f"File hasil prediksi untuk '{nama_file}' ({model_name}) tidak ditemukan di:\n{path_gambar}\n\n"
                "Pastikan opsi simpan foto dicentang lalu jalankan perbandingan.",
            )
            return

        win = ctk.CTkToplevel(self.root)
        win.title(f"Preview — {nama_file} [{model_name}]")
        win.configure(fg_color="#FFFFFF")
        win.after(100, win.lift)

        hdr = ctk.CTkFrame(win, fg_color="#F9FAFB", corner_radius=0)
        hdr.pack(fill="x")
        ctk.CTkLabel(
            hdr,
            text=f"{nama_file} ({kat})  •  {model_name}  •  {jml_bird} bird  •  Conf: {avg_conf}  •  {waktu_ms} ms",
            text_color="#111827",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
        ).pack(pady=12, padx=16)

        img = Image.open(path_gambar)
        img.thumbnail((900, 620), Image.Resampling.LANCZOS)
        foto_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)

        lbl_img = ctk.CTkLabel(win, text="", image=foto_ctk, fg_color="transparent")
        lbl_img.image = foto_ctk
        lbl_img.pack(padx=16, pady=16)

    def buka_galeri_model(self, model_name):
        folder_pred = MAP_FOLDER_MODEL.get(model_name, "")

        if not os.path.isdir(folder_pred):
            messagebox.showwarning(
                "Folder Hasil Tidak Ditemukan",
                f"Folder '{folder_pred}' belum ada.\n"
                "Jalankan perbandingan terlebih dahulu dengan opsi simpan foto dicentang.",
            )
            return

        ekstensi = (".jpg", ".jpeg", ".png", ".webp")
        daftar_file = sorted([f for f in os.listdir(folder_pred) if f.lower().endswith(ekstensi)])
        if not daftar_file:
            messagebox.showinfo("Kosong", f"Tidak ada gambar di folder {folder_pred}.")
            return

        info_map = {(row["Nama File"], row["Model"]): row for row in self.data_hasil}

        win = ctk.CTkToplevel(self.root)
        win.title(f"Galeri Lengkap — {model_name} ({len(daftar_file)} foto)")
        win.geometry("1120x720")
        win.configure(fg_color="#F3F4F6")
        win.after(100, win.lift)

        hdr = ctk.CTkFrame(win, fg_color="#FFFFFF", corner_radius=0)
        hdr.pack(fill="x")
        hdr_inner = ctk.CTkFrame(hdr, fg_color="transparent")
        hdr_inner.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(
            hdr_inner,
            text=f"Galeri Hasil Deteksi: {model_name}  ({len(daftar_file)} Foto — {folder_pred}/)",
            text_color="#111827",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
        ).pack(side="left")
        ctk.CTkLabel(
            hdr_inner,
            text="Klik foto mana saja untuk memperbesar",
            text_color="#6B7280",
            font=ctk.CTkFont(family="Segoe UI", size=12, slant="italic"),
        ).pack(side="right")
        ctk.CTkFrame(win, fg_color="#E5E7EB", height=1, corner_radius=0).pack(fill="x")

        grid_frame = ctk.CTkScrollableFrame(win, fg_color="#F3F4F6", corner_radius=0)
        grid_frame.pack(fill="both", expand=True, padx=16, pady=16)

        kolom_max = 4
        for c in range(kolom_max):
            grid_frame.columnconfigure(c, weight=1)

        win.thumbs = []
        for idx, nama_file in enumerate(daftar_file):
            path_img = os.path.join(folder_pred, nama_file)
            r, c = divmod(idx, kolom_max)

            card = ctk.CTkFrame(
                grid_frame,
                fg_color="#FFFFFF",
                border_color="#E5E7EB",
                border_width=1,
                corner_radius=10,
                cursor="hand2",
            )
            card.grid(row=r, column=c, padx=8, pady=8, sticky="n")

            img = Image.open(path_img)
            img.thumbnail((230, 180), Image.Resampling.LANCZOS)
            thumb_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            win.thumbs.append(thumb_ctk)

            lbl_img = ctk.CTkLabel(card, text="", image=thumb_ctk, fg_color="transparent", cursor="hand2")
            lbl_img.pack(padx=10, pady=(10, 0))

            row_data = info_map.get((nama_file, model_name))
            sub_text = (
                f"{row_data['Jumlah Bird']} bird  •  conf {row_data['Rata-rata Confidence']}"
                if row_data
                else "Klik untuk perbesar"
            )

            lbl_nama = ctk.CTkLabel(
                card,
                text=nama_file,
                text_color="#111827",
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                wraplength=220,
                cursor="hand2",
            )
            lbl_nama.pack(padx=10, pady=(8, 0))
            lbl_sub = ctk.CTkLabel(
                card,
                text=sub_text,
                text_color="#6B7280",
                font=ctk.CTkFont(family="Segoe UI", size=11),
                cursor="hand2",
            )
            lbl_sub.pack(padx=10, pady=(0, 10))

            def _buka_zoom(e=None, p=path_img, nf=nama_file, rd=row_data):
                zwin = ctk.CTkToplevel(win)
                zwin.title(f"Zoom — {nf} [{model_name}]")
                zwin.configure(fg_color="#FFFFFF")
                zwin.after(100, zwin.lift)
                info_txt = f"{nf}  •  {model_name}"
                if rd:
                    info_txt += f"  •  {rd['Jumlah Bird']} bird  •  Conf: {rd['Rata-rata Confidence']}  •  {rd['Waktu (ms)']} ms"
                zhdr = ctk.CTkFrame(zwin, fg_color="#F9FAFB", corner_radius=0)
                zhdr.pack(fill="x")
                ctk.CTkLabel(
                    zhdr,
                    text=info_txt,
                    text_color="#111827",
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                ).pack(pady=10, padx=16)
                im_big = Image.open(p)
                im_big.thumbnail((920, 640), Image.Resampling.LANCZOS)
                big_ctk = ctk.CTkImage(light_image=im_big, dark_image=im_big, size=im_big.size)
                lbl_big = ctk.CTkLabel(zwin, text="", image=big_ctk, fg_color="transparent")
                lbl_big.image = big_ctk
                lbl_big.pack(padx=16, pady=16)

            for widget in (card, lbl_img, lbl_nama, lbl_sub):
                widget.bind("<Button-1>", _buka_zoom)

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


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = AplikasiDeteksiBurung(root)
    root.mainloop()
