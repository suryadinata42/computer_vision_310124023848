# --- BUKTI EKSEKUSI: wajib di baris paling atas ---
from datetime import datetime

NIM = "310124023848"
WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
print("NIM  :", NIM)
print("Waktu:", WAKTU_MULAI)
# -------------------------------------------------

import os
import time
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd
import torch
from PIL import Image, ImageDraw, ImageFont, ImageTk
from torchvision.models.detection import (
    fasterrcnn_resnet50_fpn,
    FasterRCNN_ResNet50_FPN_Weights,
)
from ultralytics import YOLO

DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
SUB_YOLO = "yolo"
SUB_RCNN = "faster_cnn"
FILE_CSV = "hasil_perbandingan_arsitektur.csv"
FILE_EXCEL = "hasil_perbandingan_arsitektur.xlsx"
FILE_LOG = "riwayat_log.txt"

MAP_FOLDER_MODEL = {
    "yolo11s": os.path.join(FOLDER_HASIL, SUB_YOLO),
    "fasterrcnn_resnet50": os.path.join(FOLDER_HASIL, SUB_RCNN),
}


def tulis_log(pesan):
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = f"[{waktu}] {pesan}\n"
    with open(FILE_LOG, "a", encoding="utf-8") as f:
        f.write(baris)
    print(baris, end="")


def kategori_foto(nama_file):
    """Menentukan kondisi foto: a1-a7 = Luar Sangkar, lainnya (bukti & s1-s10) = Dalam Sangkar."""
    if nama_file.lower().startswith("a"):
        return "Luar Sangkar"
    return "Dalam Sangkar"


def gambar_anotasi_rcnn(img_pil, boxes, scores, path_simpan):
    """Menggambar bounding box & label untuk hasil Faster R-CNN lalu menyimpannya."""
    img_draw = img_pil.copy()
    draw = ImageDraw.Draw(img_draw)
    try:
        font = ImageFont.truetype("arial.ttf", max(14, img_draw.width // 45))
    except OSError:
        font = ImageFont.load_default()

    warna_kotak = "#2563EB"
    lebar_garis = max(2, img_draw.width // 250)

    for box, score in zip(boxes, scores):
        x1, y1, x2, y2 = [float(c) for c in box]
        draw.rectangle([x1, y1, x2, y2], outline=warna_kotak, width=lebar_garis)

        label = f"bird {score:.2f}"
        bbox_teks = draw.textbbox((x1, y1), label, font=font)
        tw = bbox_teks[2] - bbox_teks[0]
        th = bbox_teks[3] - bbox_teks[1]
        ty = y1 - th - 6 if y1 - th - 6 > 0 else y1

        draw.rectangle([x1, ty, x1 + tw + 10, ty + th + 6], fill=warna_kotak)
        draw.text((x1 + 5, ty + 2), label, fill="#FFFFFF", font=font)

    os.makedirs(os.path.dirname(path_simpan), exist_ok=True)
    img_draw.save(path_simpan, quality=92)


def hitung_rekap_kondisi(data_hasil, nama_model):
    """Menghitung rata-rata confidence keseluruhan, dalam sangkar, dan luar sangkar."""
    baris_model = [r for r in data_hasil if r["Arsitektur / Model"] == nama_model]

    def rata_terdeteksi(subset):
        terdeteksi = [r["Rata-rata Confidence"] for r in subset if r["Jumlah Bird"] > 0]
        avg = sum(terdeteksi) / len(terdeteksi) if terdeteksi else 0.0
        return avg, len(terdeteksi), len(subset)

    dalam = [r for r in baris_model if r["Kategori"] == "Dalam Sangkar"]
    luar = [r for r in baris_model if r["Kategori"] == "Luar Sangkar"]

    avg_all, det_all, tot_all = rata_terdeteksi(baris_model)
    avg_dalam, det_dalam, tot_dalam = rata_terdeteksi(dalam)
    avg_luar, det_luar, tot_luar = rata_terdeteksi(luar)

    return {
        "all": (avg_all, det_all, tot_all),
        "dalam": (avg_dalam, det_dalam, tot_dalam),
        "luar": (avg_luar, det_luar, tot_luar),
    }


class AplikasiModernCV:
    def __init__(self, root):
        self.root = root
        self.root.title(f"VisLab Comparator — YOLO11s vs Faster R-CNN (NIM: {NIM})")
        self.root.geometry("1100x740")
        self.root.minsize(960, 640)
        self.root.configure(bg="#F3F4F6")

        self.folder_foto = tk.StringVar(value=DEFAULT_FOLDER_FOTO)
        self.conf_var = tk.DoubleVar(value=0.25)
        self.simpan_gambar = tk.BooleanVar(value=True)
        self.progress_var = tk.DoubleVar(value=0.0)

        self.data_hasil = []
        self.ringkasan_model = []

        self.siapkan_style()
        self.buat_antarmuka()

    def siapkan_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TProgressbar", thickness=8, troughcolor="#E5E7EB", background="#2563EB", borderwidth=0)

        style.configure(
            "Modern.Treeview",
            background="#FFFFFF",
            foreground="#1F2937",
            fieldbackground="#FFFFFF",
            rowheight=30,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F9FAFB",
            foreground="#374151",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(8, 8),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", "#EFF6FF")],
            foreground=[("selected", "#1D4ED8")],
        )

    def buat_antarmuka(self):
        # ─── 1. HEADER BAR ─────────────────────────────────────────
        header = tk.Frame(self.root, bg="#FFFFFF", height=74)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_inner = tk.Frame(header, bg="#FFFFFF", padx=28)
        header_inner.pack(fill="both", expand=True)

        kiri_hdr = tk.Frame(header_inner, bg="#FFFFFF")
        kiri_hdr.pack(side="left", pady=14)
        tk.Label(
            kiri_hdr,
            text="Bird Detection Benchmark",
            bg="#FFFFFF",
            fg="#111827",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            kiri_hdr,
            text=f"YOLO11s (One-Stage)  vs  Faster R-CNN ResNet-50 (Two-Stage)  •  NIM {NIM}",
            bg="#FFFFFF",
            fg="#6B7280",
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        kanan_hdr = tk.Frame(header_inner, bg="#FFFFFF")
        kanan_hdr.pack(side="right", pady=20)
        tk.Label(
            kanan_hdr,
            text=f"●  {WAKTU_MULAI}",
            bg="#EFF6FF",
            fg="#1D4ED8",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
        ).pack()

        tk.Frame(self.root, bg="#E5E7EB", height=1).pack(fill="x")

        # ─── 2. MAIN CONTAINER ─────────────────────────────────────
        body = tk.Frame(self.root, bg="#F3F4F6", padx=28, pady=18)
        body.pack(fill="both", expand=True)

        # Card Kontrol
        card_ctrl = tk.Frame(body, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightthickness=1, padx=20, pady=16)
        card_ctrl.pack(fill="x", pady=(0, 14))

        baris_folder = tk.Frame(card_ctrl, bg="#FFFFFF")
        baris_folder.pack(fill="x", pady=(0, 12))

        tk.Label(baris_folder, text="Folder Dataset", bg="#FFFFFF", fg="#374151", font=("Segoe UI", 9, "bold"), width=15, anchor="w").pack(side="left")
        tk.Entry(
            baris_folder,
            textvariable=self.folder_foto,
            bg="#F9FAFB",
            fg="#111827",
            relief="flat",
            highlightbackground="#D1D5DB",
            highlightthickness=1,
            font=("Segoe UI", 9),
        ).pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        tk.Button(
            baris_folder,
            text="Browse...",
            command=self.pilih_folder,
            bg="#F3F4F6",
            fg="#374151",
            activebackground="#E5E7EB",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left")

        baris_opsi = tk.Frame(card_ctrl, bg="#FFFFFF")
        baris_opsi.pack(fill="x")

        tk.Label(baris_opsi, text="Confidence", bg="#FFFFFF", fg="#374151", font=("Segoe UI", 9, "bold"), width=15, anchor="w").pack(side="left")
        ttk.Scale(
            baris_opsi,
            from_=0.10,
            to=0.90,
            variable=self.conf_var,
            orient="horizontal",
            length=190,
            command=lambda v: self.lbl_conf.config(text=f"{float(v):.2f}"),
        ).pack(side="left")
        self.lbl_conf = tk.Label(
            baris_opsi,
            text=f"{self.conf_var.get():.2f}",
            bg="#EFF6FF",
            fg="#1D4ED8",
            font=("Segoe UI", 9, "bold"),
            width=5,
            pady=2,
        )
        self.lbl_conf.pack(side="left", padx=(8, 22))

        tk.Checkbutton(
            baris_opsi,
            text="Simpan foto ke hasil_foto/yolo & hasil_foto/faster_cnn",
            variable=self.simpan_gambar,
            bg="#FFFFFF",
            fg="#374151",
            activebackground="#FFFFFF",
            font=("Segoe UI", 9),
            cursor="hand2",
        ).pack(side="left")

        # Baris Tombol Aksi
        baris_btn = tk.Frame(body, bg="#F3F4F6")
        baris_btn.pack(fill="x", pady=(0, 12))

        self.btn_jalan = tk.Button(
            baris_btn,
            text="▶   Jalankan Perbandingan",
            command=self.mulai_thread,
            bg="#111827",
            fg="#FFFFFF",
            activebackground="#374151",
            activeforeground="#FFFFFF",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=18,
            pady=9,
            cursor="hand2",
        )
        self.btn_jalan.pack(side="left", padx=(0, 8))

        self.btn_csv = tk.Button(
            baris_btn,
            text="Export CSV",
            command=self.export_csv,
            bg="#FFFFFF",
            fg="#374151",
            activebackground="#F9FAFB",
            highlightbackground="#D1D5DB",
            highlightthickness=1,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        )
        self.btn_csv.pack(side="left", padx=(0, 6))

        self.btn_excel = tk.Button(
            baris_btn,
            text="Export Excel",
            command=self.export_excel,
            bg="#FFFFFF",
            fg="#059669",
            activebackground="#ECFDF5",
            highlightbackground="#A7F3D0",
            highlightthickness=1,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        )
        self.btn_excel.pack(side="left", padx=(0, 12))

        self.btn_preview = tk.Button(
            baris_btn,
            text="👁  Lihat Gambar",
            command=lambda: self.buka_preview_gambar(None),
            bg="#FFFFFF",
            fg="#1D4ED8",
            activebackground="#EFF6FF",
            highlightbackground="#BFDBFE",
            highlightthickness=1,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        )
        self.btn_preview.pack(side="left", padx=(0, 6))

        self.btn_galeri_yolo = tk.Button(
            baris_btn,
            text="🖼  Full YOLO11s",
            command=lambda: self.buka_galeri_model("yolo11s"),
            bg="#FFFFFF",
            fg="#059669",
            activebackground="#ECFDF5",
            highlightbackground="#A7F3D0",
            highlightthickness=1,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        )
        self.btn_galeri_yolo.pack(side="left", padx=(0, 6))

        self.btn_galeri_rcnn = tk.Button(
            baris_btn,
            text="🖼  Full Faster R-CNN",
            command=lambda: self.buka_galeri_model("fasterrcnn_resnet50"),
            bg="#FFFFFF",
            fg="#2563EB",
            activebackground="#EFF6FF",
            highlightbackground="#BFDBFE",
            highlightthickness=1,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
        )
        self.btn_galeri_rcnn.pack(side="left", padx=(0, 12))

        # Status & Progress bar
        baris_status = tk.Frame(body, bg="#F3F4F6")
        baris_status.pack(fill="x", pady=(0, 12))
        self.lbl_status = tk.Label(baris_status, text="Siap dijalankan.", bg="#F3F4F6", fg="#6B7280", font=("Segoe UI", 9))
        self.lbl_status.pack(anchor="w", pady=(0, 4))
        self.progress = ttk.Progressbar(baris_status, variable=self.progress_var, maximum=100, mode="determinate")
        self.progress.pack(fill="x")

        # ─── 3. KARTU RINGKASAN STATISTIK ──────────────────────────
        baris_stat = tk.Frame(body, bg="#F3F4F6")
        baris_stat.pack(fill="x", pady=(0, 12))
        baris_stat.columnconfigure(0, weight=1)
        baris_stat.columnconfigure(1, weight=1)

        self.card_yolo, self.lbl_yolo_val, self.lbl_yolo_sub = self.buat_kartu_stat(
            baris_stat, "YOLO11s  (One-Stage)", "#059669", 0
        )
        self.card_rcnn, self.lbl_rcnn_val, self.lbl_rcnn_sub = self.buat_kartu_stat(
            baris_stat, "Faster R-CNN ResNet-50  (Two-Stage)", "#2563EB", 1
        )

        # ─── 4. TABEL HASIL ────────────────────────────────────────
        tk.Label(
            body,
            text="💡 Pilih baris di tabel lalu klik 'Lihat Gambar' (atau double-click) untuk melihat kotak prediksi. Klik 'Full YOLO11s' / 'Full Faster R-CNN' untuk galeri lengkap.",
            bg="#F3F4F6",
            fg="#6B7280",
            font=("Segoe UI", 8, "italic"),
        ).pack(anchor="w", pady=(0, 4))

        card_tabel = tk.Frame(body, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightthickness=1)
        card_tabel.pack(fill="both", expand=True)

        kolom = ("file", "kategori", "model", "jumlah_bird", "avg_conf", "waktu_ms")
        self.tree = ttk.Treeview(card_tabel, columns=kolom, show="headings", style="Modern.Treeview")
        self.tree.heading("file", text="Nama File")
        self.tree.heading("kategori", text="Kondisi")
        self.tree.heading("model", text="Arsitektur / Model")
        self.tree.heading("jumlah_bird", text="Jumlah Bird")
        self.tree.heading("avg_conf", text="Rata-rata Confidence")
        self.tree.heading("waktu_ms", text="Waktu (ms)")

        self.tree.column("file", width=250, anchor="w")
        self.tree.column("kategori", width=130, anchor="center")
        self.tree.column("model", width=180, anchor="center")
        self.tree.column("jumlah_bird", width=100, anchor="center")
        self.tree.column("avg_conf", width=140, anchor="center")
        self.tree.column("waktu_ms", width=110, anchor="center")

        self.tree.tag_configure("genap", background="#FFFFFF")
        self.tree.tag_configure("ganjil", background="#F9FAFB")

        scroll = ttk.Scrollbar(card_tabel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self.buka_preview_gambar)

    def buat_kartu_stat(self, parent, judul, warna_aksen, kolom):
        pad = (0, 7) if kolom == 0 else (7, 0)
        card = tk.Frame(parent, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightthickness=1)
        card.grid(row=0, column=kolom, sticky="ew", padx=pad)

        tk.Frame(card, bg=warna_aksen, width=4).pack(side="left", fill="y")
        isi = tk.Frame(card, bg="#FFFFFF", padx=16, pady=10)
        isi.pack(side="left", fill="both", expand=True)

        tk.Label(isi, text=judul, bg="#FFFFFF", fg="#6B7280", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        lbl_val = tk.Label(isi, text="—", bg="#FFFFFF", fg="#111827", font=("Segoe UI", 15, "bold"))
        lbl_val.pack(anchor="w", pady=(2, 0))
        lbl_sub = tk.Label(isi, text="Menunggu eksekusi...", bg="#FFFFFF", fg="#9CA3AF", font=("Segoe UI", 8))
        lbl_sub.pack(anchor="w")
        return card, lbl_val, lbl_sub

    def pilih_folder(self):
        folder = filedialog.askdirectory(title="Pilih Folder Berisi Foto Uji")
        if folder:
            self.folder_foto.set(folder)

    def mulai_thread(self):
        self.btn_jalan.config(state="disabled", text="⏳  Memproses...")
        self.progress_var.set(0)
        self.lbl_status.config(text="Menyiapkan model...")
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

        dir_simpan_yolo = MAP_FOLDER_MODEL["yolo11s"]
        dir_simpan_rcnn = MAP_FOLDER_MODEL["fasterrcnn_resnet50"]
        if simpan:
            os.makedirs(dir_simpan_yolo, exist_ok=True)
            os.makedirs(dir_simpan_rcnn, exist_ok=True)

        total_langkah = len(daftar_foto) * 2
        langkah = 0
        tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")

        # ── 1. YOLO11s ─────────────────────────────────────────────
        label_yolo = "yolo11s"
        self.root.after(0, lambda: self.lbl_status.config(text="Menjalankan YOLO11s..."))
        model_yolo = YOLO("yolo11s.pt")

        total_bird, semua_conf, total_ms = 0, [], 0.0
        for i, nama_file in enumerate(daftar_foto, start=1):
            path_foto = os.path.join(folder, nama_file)
            kat = kategori_foto(nama_file)
            t0 = time.perf_counter()
            results = model_yolo.predict(
                source=path_foto,
                conf=conf,
                classes=[14],
                save=False,
                verbose=False,
            )
            waktu_ms = (time.perf_counter() - t0) * 1000
            total_ms += waktu_ms

            if simpan:
                results[0].save(filename=os.path.join(dir_simpan_yolo, nama_file))

            bird_confs = [float(b.conf[0]) for b in results[0].boxes]
            jml_bird = len(bird_confs)
            avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0

            total_bird += jml_bird
            semua_conf.extend(bird_confs)

            self.data_hasil.append({
                "Nama File": nama_file,
                "Kategori": kat,
                "Arsitektur / Model": label_yolo,
                "Jumlah Bird": jml_bird,
                "Rata-rata Confidence": round(avg_conf, 2) if jml_bird > 0 else 0.0,
                "Waktu (ms)": round(waktu_ms, 1),
            })

            langkah += 1
            tag = "genap" if langkah % 2 == 0 else "ganjil"
            baris_ui = (nama_file, kat, label_yolo, jml_bird, f"{avg_conf:.2f}" if jml_bird > 0 else "-", f"{waktu_ms:.1f}")
            pct = (langkah / total_langkah) * 100
            self.root.after(0, lambda b=baris_ui, t=tag, p=pct: (self.tree.insert("", "end", values=b, tags=(t,)), self.progress_var.set(p)))
            print(f"[{label_yolo}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> {jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms")

        rekap_yolo = hitung_rekap_kondisi(self.data_hasil, label_yolo)
        rata_ms_yolo = total_ms / len(daftar_foto)
        self.ringkasan_model.append({
            "Arsitektur / Model": label_yolo,
            "Total Bird": total_bird,
            "Rata-rata Conf Keseluruhan": round(rekap_yolo["all"][0], 2),
            "Rata-rata Conf Dalam Sangkar": round(rekap_yolo["dalam"][0], 2),
            "Rata-rata Conf Luar Sangkar": round(rekap_yolo["luar"][0], 2),
            "Rata-rata Waktu (ms/foto)": round(rata_ms_yolo, 1),
        })
        self.root.after(0, lambda tb=total_bird, r=rekap_yolo, rm=rata_ms_yolo: (
            self.lbl_yolo_val.config(text=f"{tb} bird  •  conf {r['all'][0]:.2f}"),
            self.lbl_yolo_sub.config(text=f"Dalam: {r['dalam'][0]:.2f} | Luar: {r['luar'][0]:.2f} | {rm:.1f} ms/foto"),
        ))
        tulis_log(f"SELESAI {label_yolo} | Total bird: {total_bird} | avg conf: {rekap_yolo['all'][0]:.2f} | {rata_ms_yolo:.1f} ms/foto")

        # ── 2. Faster R-CNN ResNet-50 ──────────────────────────────
        try:
            label_rcnn = "fasterrcnn_resnet50"
            self.root.after(0, lambda: self.lbl_status.config(text="Memuat Faster R-CNN ResNet-50..."))
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
            model_rcnn = fasterrcnn_resnet50_fpn(weights=weights).to(device)
            model_rcnn.eval()
            preprocess = weights.transforms()
            BIRD_CLASS_ID_TORCHVISION = 16

            total_bird, semua_conf, total_ms = 0, [], 0.0
            with torch.no_grad():
                for i, nama_file in enumerate(daftar_foto, start=1):
                    self.root.after(0, lambda idx=i, nf=nama_file: self.lbl_status.config(text=f"Faster R-CNN ({idx}/{len(daftar_foto)}): {nf}"))
                    path_foto = os.path.join(folder, nama_file)
                    kat = kategori_foto(nama_file)
                    img = Image.open(path_foto).convert("RGB")
                    tensor_img = preprocess(img).unsqueeze(0).to(device)

                    t0 = time.perf_counter()
                    output = model_rcnn(tensor_img)[0]
                    waktu_ms = (time.perf_counter() - t0) * 1000
                    total_ms += waktu_ms

                    labels = output["labels"].cpu().numpy()
                    scores = output["scores"].cpu().numpy()
                    boxes = output["boxes"].cpu().numpy()

                    mask = (labels == BIRD_CLASS_ID_TORCHVISION) & (scores >= conf)
                    bird_boxes = boxes[mask]
                    bird_confs = [float(s) for s in scores[mask]]
                    jml_bird = len(bird_confs)
                    avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0

                    if simpan:
                        gambar_anotasi_rcnn(img, bird_boxes, bird_confs, os.path.join(dir_simpan_rcnn, nama_file))

                    total_bird += jml_bird
                    semua_conf.extend(bird_confs)

                    self.data_hasil.append({
                        "Nama File": nama_file,
                        "Kategori": kat,
                        "Arsitektur / Model": label_rcnn,
                        "Jumlah Bird": jml_bird,
                        "Rata-rata Confidence": round(avg_conf, 2) if jml_bird > 0 else 0.0,
                        "Waktu (ms)": round(waktu_ms, 1),
                    })

                    langkah += 1
                    tag = "genap" if langkah % 2 == 0 else "ganjil"
                    baris_ui = (nama_file, kat, label_rcnn, jml_bird, f"{avg_conf:.2f}" if jml_bird > 0 else "-", f"{waktu_ms:.1f}")
                    pct = (langkah / total_langkah) * 100
                    self.root.after(0, lambda b=baris_ui, t=tag, p=pct: (self.tree.insert("", "end", values=b, tags=(t,)), self.progress_var.set(p)))
                    print(f"[{label_rcnn}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> {jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms")

            rekap_rcnn = hitung_rekap_kondisi(self.data_hasil, label_rcnn)
            rata_ms_rcnn = total_ms / len(daftar_foto)
            self.ringkasan_model.append({
                "Arsitektur / Model": label_rcnn,
                "Total Bird": total_bird,
                "Rata-rata Conf Keseluruhan": round(rekap_rcnn["all"][0], 2),
                "Rata-rata Conf Dalam Sangkar": round(rekap_rcnn["dalam"][0], 2),
                "Rata-rata Conf Luar Sangkar": round(rekap_rcnn["luar"][0], 2),
                "Rata-rata Waktu (ms/foto)": round(rata_ms_rcnn, 1),
            })
            self.root.after(0, lambda tb=total_bird, r=rekap_rcnn, rm=rata_ms_rcnn: (
                self.lbl_rcnn_val.config(text=f"{tb} bird  •  conf {r['all'][0]:.2f}"),
                self.lbl_rcnn_sub.config(text=f"Dalam: {r['dalam'][0]:.2f} | Luar: {r['luar'][0]:.2f} | {rm:.1f} ms/foto"),
            ))
            tulis_log(f"SELESAI {label_rcnn} | Total bird: {total_bird} | avg conf: {rekap_rcnn['all'][0]:.2f} | {rata_ms_rcnn:.1f} ms/foto")

        except Exception as e:
            tulis_log(f"ERROR FASTER R-CNN: {e}")
            self.root.after(0, self.selesai_proses, f"Error Faster R-CNN: {e}")
            return

        # ── 3. CETAK RINGKASAN RATA-RATA DI TERMINAL ───────────────
        print("\n" + "=" * 64)
        print(f"RINGKASAN RATA-RATA CONFIDENCE (NIM: {NIM} | Conf >= {conf})")
        print("=" * 64)
        for judul, rkp, ms in [
            ("YOLO11s", rekap_yolo, rata_ms_yolo),
            ("Faster R-CNN ResNet-50", rekap_rcnn, rata_ms_rcnn),
        ]:
            print(f"[{judul}]")
            print(f"  - Rata-rata Confidence Keseluruhan : {rkp['all'][0]:.2f}  ({rkp['all'][1]}/{rkp['all'][2]} foto terdeteksi)")
            print(f"  - Rata-rata Dalam Sangkar          : {rkp['dalam'][0]:.2f}  ({rkp['dalam'][1]}/{rkp['dalam'][2]} foto terdeteksi)")
            print(f"  - Rata-rata Di Luar Sangkar        : {rkp['luar'][0]:.2f}  ({rkp['luar'][1]}/{rkp['luar'][2]} foto terdeteksi)")
            print(f"  - Rata-rata Waktu Proses           : {ms:.1f} ms/foto")
        print("=" * 64)

        # Otomatis export CSV & Excel
        self.simpan_csv(FILE_CSV)
        self.simpan_excel(FILE_EXCEL)
        print(f"Results saved to {FOLDER_HASIL}/ (yolo & faster_cnn), {FILE_CSV}, and {FILE_EXCEL}\n")
        self.root.after(0, self.selesai_proses, f"Selesai! Tersimpan di '{FOLDER_HASIL}/', {FILE_CSV} & {FILE_EXCEL}")

    def selesai_proses(self, pesan):
        self.lbl_status.config(text=pesan)
        self.btn_jalan.config(state="normal", text="▶   Jalankan Perbandingan")

    def buka_preview_gambar(self, event=None):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo(
                "Pilih Foto Terlebih Dahulu",
                "Silakan klik salah satu baris pada tabel hasil terlebih dahulu, lalu tekan 'Lihat Gambar'.",
            )
            return

        values = self.tree.item(selected[0], "values")
        nama_file, kat, model_name, jml_bird, avg_conf, waktu_ms = values

        folder_model = MAP_FOLDER_MODEL.get(model_name, "")
        path_gambar = os.path.join(folder_model, nama_file)

        if not os.path.exists(path_gambar):
            messagebox.showwarning(
                "Gambar Tidak Ditemukan",
                f"File hasil prediksi untuk '{nama_file}' ({model_name}) tidak ditemukan di:\n{path_gambar}\n\n"
                "Pastikan opsi simpan foto dicentang lalu jalankan perbandingan.",
            )
            return

        win = tk.Toplevel(self.root)
        win.title(f"Preview — {nama_file}  [{model_name}]")
        win.configure(bg="#FFFFFF")

        tk.Label(
            win,
            text=f"{nama_file} ({kat})  •  {model_name}  •  {jml_bird} bird  •  Conf: {avg_conf}  •  {waktu_ms} ms",
            bg="#F9FAFB",
            fg="#111827",
            font=("Segoe UI", 10, "bold"),
            pady=10,
            padx=16,
        ).pack(fill="x")

        img = Image.open(path_gambar)
        img.thumbnail((900, 620), Image.Resampling.LANCZOS)
        foto_tk = ImageTk.PhotoImage(img)

        lbl_img = tk.Label(win, image=foto_tk, bg="#FFFFFF", padx=16, pady=16)
        lbl_img.image = foto_tk
        lbl_img.pack()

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

        info_map = {
            (row["Nama File"], row["Arsitektur / Model"]): row
            for row in self.data_hasil
        }

        win = tk.Toplevel(self.root)
        win.title(f"Galeri Lengkap — {model_name} ({len(daftar_file)} foto)")
        win.geometry("1120x720")
        win.configure(bg="#F3F4F6")

        hdr = tk.Frame(win, bg="#FFFFFF", padx=20, pady=12)
        hdr.pack(fill="x")
        tk.Label(
            hdr,
            text=f"Galeri Hasil Deteksi: {model_name}  ({len(daftar_file)} Foto — {folder_pred}/)",
            bg="#FFFFFF",
            fg="#111827",
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left")
        tk.Label(
            hdr,
            text="Klik foto mana saja untuk memperbesar",
            bg="#FFFFFF",
            fg="#6B7280",
            font=("Segoe UI", 9, "italic"),
        ).pack(side="right")
        tk.Frame(win, bg="#E5E7EB", height=1).pack(fill="x")

        canvas = tk.Canvas(win, bg="#F3F4F6", highlightthickness=0)
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        grid_frame = tk.Frame(canvas, bg="#F3F4F6", padx=16, pady=16)

        grid_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=grid_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        win.protocol("WM_DELETE_WINDOW", lambda: (canvas.unbind_all("<MouseWheel>"), win.destroy()))

        win.thumbs = []
        kolom_max = 4
        for idx, nama_file in enumerate(daftar_file):
            path_img = os.path.join(folder_pred, nama_file)
            r, c = divmod(idx, kolom_max)

            card = tk.Frame(
                grid_frame,
                bg="#FFFFFF",
                highlightbackground="#E5E7EB",
                highlightthickness=1,
                padx=8,
                pady=8,
                cursor="hand2",
            )
            card.grid(row=r, column=c, padx=8, pady=8, sticky="n")

            img = Image.open(path_img)
            img.thumbnail((230, 180), Image.Resampling.LANCZOS)
            thumb_tk = ImageTk.PhotoImage(img)
            win.thumbs.append(thumb_tk)

            lbl_img = tk.Label(card, image=thumb_tk, bg="#FFFFFF", cursor="hand2")
            lbl_img.pack()

            row_data = info_map.get((nama_file, model_name))
            sub_text = (
                f"{row_data['Jumlah Bird']} bird  •  conf {row_data['Rata-rata Confidence']}"
                if row_data
                else "Klik untuk perbesar"
            )

            lbl_nama = tk.Label(card, text=nama_file, bg="#FFFFFF", fg="#111827", font=("Segoe UI", 8, "bold"), wraplength=220)
            lbl_nama.pack(pady=(6, 0))
            lbl_sub = tk.Label(card, text=sub_text, bg="#FFFFFF", fg="#6B7280", font=("Segoe UI", 8))
            lbl_sub.pack()

            def _buka_zoom(e=None, p=path_img, nf=nama_file, rd=row_data):
                zwin = tk.Toplevel(win)
                zwin.title(f"Zoom — {nf} [{model_name}]")
                zwin.configure(bg="#FFFFFF")
                info_txt = f"{nf}  •  {model_name}"
                if rd:
                    info_txt += f"  •  {rd['Jumlah Bird']} bird  •  Conf: {rd['Rata-rata Confidence']}  •  {rd['Waktu (ms)']} ms"
                tk.Label(zwin, text=info_txt, bg="#F9FAFB", fg="#111827", font=("Segoe UI", 10, "bold"), pady=8, padx=14).pack(fill="x")
                im_big = Image.open(p)
                im_big.thumbnail((920, 640), Image.Resampling.LANCZOS)
                big_tk = ImageTk.PhotoImage(im_big)
                lbl_big = tk.Label(zwin, image=big_tk, bg="#FFFFFF", padx=12, pady=12)
                lbl_big.image = big_tk
                lbl_big.pack()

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
    root = tk.Tk()
    app = AplikasiModernCV(root)
    root.mainloop()