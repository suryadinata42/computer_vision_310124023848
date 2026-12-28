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
MAP_FOLDER_MODEL = {k: os.path.join(FOLDER_HASIL, k) for k, _, _ in DAFTAR_MODEL}
CARD = dict(fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
BTN = dict(height=34, fg_color="#FFFFFF", hover_color="#F1F5F9", text_color="#1E293B", border_width=1, border_color="#CBD5E1")


# 3. Fungsi Bantu (Logging, Kategori Foto, & Rekap Statistik)
def tulis_log(pesan):
    baris = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {pesan}\n"
    with open(FILE_LOG, "a", encoding="utf-8") as f:
        f.write(baris)
    print(baris, end="")


def kategori_foto(nama_file):
    return "Luar Sangkar" if nama_file.lower().startswith("a") else "Dalam Sangkar"


def hitung_rekap_kondisi(data_hasil, nama_model):
    baris_model = [r for r in data_hasil if r["Model"] == nama_model]

    def rata_terdeteksi(subset):
        terdeteksi = [r["Rata-rata Confidence"] for r in subset if r["Jumlah Bird"] > 0]
        return (sum(terdeteksi) / len(terdeteksi) if terdeteksi else 0.0), len(terdeteksi), len(subset)

    dalam = [r for r in baris_model if r["Kategori"] == "Dalam Sangkar"]
    luar = [r for r in baris_model if r["Kategori"] == "Luar Sangkar"]
    return {"all": rata_terdeteksi(baris_model), "dalam": rata_terdeteksi(dalam), "luar": rata_terdeteksi(luar)}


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
        self.data_hasil, self.ringkasan_model = [], []
        self.f_judul = ctk.CTkFont("Segoe UI", 16, "bold")
        self.f_bold = ctk.CTkFont("Segoe UI", 12, "bold")
        self.buat_antarmuka()

    def buat_antarmuka(self):
        # Header & Panel Kontrol
        hdr = ctk.CTkFrame(self.root, fg_color="#FFFFFF", corner_radius=0, border_width=1, border_color="#E2E8F0")
        hdr.pack(fill="x")
        ctk.CTkLabel(hdr, text=f"Bird Detection Benchmark • YOLO11n vs YOLO11s (NIM {NIM})", font=self.f_judul, text_color="#0F172A").pack(side="left", padx=18, pady=10)
        ctk.CTkLabel(hdr, text=f"● {WAKTU_MULAI}", font=self.f_bold, text_color="#2563EB").pack(side="right", padx=18)

        panel = ctk.CTkFrame(self.root, **CARD)
        panel.pack(fill="x", padx=18, pady=(10, 6))
        r1 = ctk.CTkFrame(panel, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(8, 4))
        ctk.CTkLabel(r1, text="Folder Dataset", width=100, anchor="w", font=self.f_bold).pack(side="left")
        ctk.CTkEntry(r1, textvariable=self.folder_foto, height=32).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(r1, text="Browse...", width=88, command=self.pilih_folder, font=self.f_bold, **BTN).pack(side="left")

        r2 = ctk.CTkFrame(panel, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkLabel(r2, text="Confidence", width=100, anchor="w", font=self.f_bold).pack(side="left")
        ctk.CTkSlider(r2, from_=0.10, to=0.90, number_of_steps=80, variable=self.conf_var, width=190,
                      command=lambda v: self.lbl_conf.configure(text=f"{float(v):.2f}")).pack(side="left")
        self.lbl_conf = ctk.CTkLabel(r2, text=f"{self.conf_var.get():.2f}", width=44, fg_color="#EFF6FF", text_color="#1D4ED8", corner_radius=6, font=self.f_bold)
        self.lbl_conf.pack(side="left", padx=(8, 16))
        ctk.CTkCheckBox(r2, text="Simpan foto hasil ke hasil_foto/yolo11n & hasil_foto/yolo11s", variable=self.simpan_gambar).pack(side="left")

        # Baris Tombol Aksi
        baris_btn = ctk.CTkFrame(self.root, fg_color="transparent")
        baris_btn.pack(fill="x", padx=18, pady=(0, 6))
        self.btn_jalan = ctk.CTkButton(baris_btn, text="▶ Jalankan Perbandingan", height=34, fg_color="#0F172A", hover_color="#334155", font=self.f_bold, command=self.mulai_thread)
        self.btn_jalan.pack(side="left", padx=(0, 8))
        for teks, cmd in [
            ("Export CSV", lambda: self.export_file(".csv", "CSV", FILE_CSV, self.simpan_csv)),
            ("Export Excel", lambda: self.export_file(".xlsx", "Excel", FILE_EXCEL, self.simpan_excel)),
            ("Lihat Gambar", lambda: self.buka_preview_gambar(None)),
            ("Full YOLO11n", lambda: self.buka_galeri_model("yolo11n")),
            ("Full YOLO11s", lambda: self.buka_galeri_model("yolo11s")),
        ]:
            ctk.CTkButton(baris_btn, text=teks, width=106, font=self.f_bold, command=cmd, **BTN).pack(side="left", padx=3)

        # Status, Progress Bar, & Kartu Ringkasan
        self.lbl_status = ctk.CTkLabel(self.root, text="Siap dijalankan.", anchor="w", text_color="#64748B")
        self.lbl_status.pack(fill="x", padx=20)
        self.progress = ctk.CTkProgressBar(self.root, height=8)
        self.progress.set(0.0)
        self.progress.pack(fill="x", padx=18, pady=(2, 8))

        baris_stat = ctk.CTkFrame(self.root, fg_color="transparent")
        baris_stat.pack(fill="x", padx=18, pady=(0, 8))
        baris_stat.columnconfigure((0, 1), weight=1)
        self.kartu_stat = {
            "yolo11n": self.buat_kartu_stat(baris_stat, "YOLO11n (Nano — Lebih Ringan & Cepat)", "#059669", 0),
            "yolo11s": self.buat_kartu_stat(baris_stat, "YOLO11s (Small — Lebih Akurat)", "#2563EB", 1),
        }

        # Tabel Hasil Deteksi
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF", foreground="#1E293B", rowheight=27, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#F1F5F9", foreground="#334155", relief="flat", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1D4ED8")])

        frame_tbl = ctk.CTkFrame(self.root, **CARD)
        frame_tbl.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        kolom = [("file", "Nama File", 250, "w"), ("kategori", "Kategori", 130, "center"), ("model", "Model", 110, "center"),
                 ("jumlah_bird", "Jumlah Bird", 100, "center"), ("avg_conf", "Rata-rata Confidence", 140, "center"), ("waktu_ms", "Waktu (ms)", 100, "center")]
        self.tree = ttk.Treeview(frame_tbl, columns=[k[0] for k in kolom], show="headings")
        for key, teks, lebar, rata in kolom:
            self.tree.heading(key, text=teks)
            self.tree.column(key, width=lebar, anchor=rata)
        scroll = ctk.CTkScrollbar(frame_tbl, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=6, pady=8)
        self.tree.bind("<Double-1>", self.buka_preview_gambar)

    def buat_kartu_stat(self, parent, judul, warna, kolom):
        card = ctk.CTkFrame(parent, **CARD)
        card.grid(row=0, column=kolom, sticky="ew", padx=(0, 5) if kolom == 0 else (5, 0))
        ctk.CTkLabel(card, text=judul, anchor="w", font=self.f_bold, text_color=warna).pack(fill="x", padx=12, pady=(6, 0))
        lbl_val = ctk.CTkLabel(card, text="—", anchor="w", font=self.f_judul, text_color="#0F172A")
        lbl_val.pack(fill="x", padx=12)
        lbl_sub = ctk.CTkLabel(card, text="Menunggu eksekusi...", anchor="w", text_color="#64748B")
        lbl_sub.pack(fill="x", padx=12, pady=(0, 6))
        return lbl_val, lbl_sub

    # 5. Kontrol Input & Thread Deteksi
    def pilih_folder(self):
        folder = filedialog.askdirectory(title="Pilih Folder Berisi Foto Uji")
        if folder:
            self.folder_foto.set(folder)

    def mulai_thread(self):
        self.btn_jalan.configure(state="disabled", text="⏳ Memproses...")
        self.progress.set(0.0)
        self.lbl_status.configure(text="Menyiapkan model YOLO11...")
        threading.Thread(target=self.jalankan_deteksi, daemon=True).start()

    def jalankan_deteksi(self):
        folder, conf, simpan = self.folder_foto.get(), round(self.conf_var.get(), 2), self.simpan_gambar.get()
        if not os.path.isdir(folder):
            self.root.after(0, lambda: messagebox.showerror("Error", f"Folder '{folder}' tidak ditemukan."))
            return self.root.after(0, self.selesai_proses, "Folder tidak ditemukan.")

        daftar_foto = sorted([f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))])
        if not daftar_foto:
            self.root.after(0, lambda: messagebox.showwarning("Kosong", "Tidak ada file gambar di folder tersebut."))
            return self.root.after(0, self.selesai_proses, "Folder kosong.")

        self.data_hasil, self.ringkasan_model = [], []
        self.root.after(0, lambda: [self.tree.delete(i) for i in self.tree.get_children()])
        if simpan:
            for d in MAP_FOLDER_MODEL.values():
                os.makedirs(d, exist_ok=True)

        total_langkah, langkah, rekap_akhir = len(daftar_foto) * len(DAFTAR_MODEL), 0, []
        tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")

        try:
            for kode_model, file_weight, label_tampil in DAFTAR_MODEL:
                self.root.after(0, lambda lt=label_tampil: self.lbl_status.configure(text=f"Memuat & menjalankan {lt}..."))
                model, dir_simpan = YOLO(file_weight), MAP_FOLDER_MODEL[kode_model]
                total_bird, total_ms = 0, 0.0

                for i, nama_file in enumerate(daftar_foto, start=1):
                    self.root.after(0, lambda lt=label_tampil, idx=i, nf=nama_file: self.lbl_status.configure(text=f"{lt} ({idx}/{len(daftar_foto)}): {nf}"))
                    path_foto, kat = os.path.join(folder, nama_file), kategori_foto(nama_file)

                    t0 = time.perf_counter()
                    results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)
                    waktu_ms = (time.perf_counter() - t0) * 1000
                    total_ms += waktu_ms
                    if simpan:
                        results[0].save(filename=os.path.join(dir_simpan, nama_file))

                    # Hitung statistik khusus kelas 14 (bird)
                    bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]
                    jml_bird = len(bird_confs)
                    avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0
                    total_bird += jml_bird

                    self.data_hasil.append({
                        "Nama File": nama_file, "Kategori": kat, "Model": kode_model,
                        "Jumlah Bird": jml_bird, "Rata-rata Confidence": round(avg_conf, 2) if jml_bird > 0 else 0.0,
                        "Waktu (ms)": round(waktu_ms, 1),
                    })
                    langkah += 1
                    baris = (nama_file, kat, kode_model, jml_bird, f"{avg_conf:.2f}" if jml_bird > 0 else "-", f"{waktu_ms:.1f}")
                    self.root.after(0, lambda b=baris, p=langkah / total_langkah: (self.tree.insert("", "end", values=b), self.progress.set(p)))
                    print(f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> {jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms")

                rekap, rata_ms = hitung_rekap_kondisi(self.data_hasil, kode_model), total_ms / len(daftar_foto)
                rekap_akhir.append((label_tampil, rekap, rata_ms))
                self.ringkasan_model.append({
                    "Model": kode_model, "Total Bird": total_bird,
                    "Rata-rata Conf Keseluruhan": round(rekap["all"][0], 2),
                    "Rata-rata Conf Dalam Sangkar": round(rekap["dalam"][0], 2),
                    "Rata-rata Conf Luar Sangkar": round(rekap["luar"][0], 2),
                    "Rata-rata Waktu (ms/foto)": round(rata_ms, 1),
                })
                lbl_val, lbl_sub = self.kartu_stat[kode_model]
                tv = f"{total_bird} bird • conf {rekap['all'][0]:.2f}"
                ts = f"Dalam: {rekap['dalam'][0]:.2f} | Luar: {rekap['luar'][0]:.2f} | {rata_ms:.1f} ms/foto"
                self.root.after(0, lambda lv=lbl_val, ls=lbl_sub, a=tv, b=ts: (lv.configure(text=a), ls.configure(text=b)))
                tulis_log(f"SELESAI {kode_model} | Total bird: {total_bird} | avg conf: {rekap['all'][0]:.2f} | {rata_ms:.1f} ms/foto")
        except Exception as e:
            tulis_log(f"ERROR EKSEKUSI: {e}")
            self.root.after(0, lambda err=e: messagebox.showerror("Error", f"Terjadi kesalahan saat deteksi:\n{err}"))
            return self.root.after(0, self.selesai_proses, f"Error: {e}")

        # Cetak ringkasan akhir di terminal & auto-export CSV/Excel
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
        self.btn_jalan.configure(state="normal", text="▶ Jalankan Perbandingan")

    # 6. Preview Gambar & Galeri Model
    def tampilkan_gambar(self, parent, judul, info_teks, path_gambar):
        win = ctk.CTkToplevel(parent)
        win.title(judul)
        win.configure(fg_color="#FFFFFF")
        win.after(100, win.lift)
        ctk.CTkLabel(win, text=info_teks, font=self.f_bold, text_color="#0F172A").pack(fill="x", padx=14, pady=(10, 6))
        img = Image.open(path_gambar)
        img.thumbnail((900, 620), Image.Resampling.LANCZOS)
        foto_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
        lbl = ctk.CTkLabel(win, text="", image=foto_ctk)
        lbl.image = foto_ctk
        lbl.pack(padx=14, pady=(0, 14))

    def buka_preview_gambar(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Pilih Foto", "Pilih salah satu baris di tabel terlebih dahulu.")
        nama_file, kat, model_name, jml_bird, avg_conf, waktu_ms = self.tree.item(sel[0], "values")
        path = os.path.join(MAP_FOLDER_MODEL.get(model_name, ""), nama_file)
        if not os.path.exists(path):
            return messagebox.showwarning("Tidak Ditemukan", f"File hasil tidak ditemukan:\n{path}")
        info = f"{nama_file} ({kat}) • {model_name} • {jml_bird} bird • Conf: {avg_conf} • {waktu_ms} ms"
        self.tampilkan_gambar(self.root, f"Preview — {nama_file} [{model_name}]", info, path)

    def buka_galeri_model(self, model_name):
        folder_pred = MAP_FOLDER_MODEL.get(model_name, "")
        if not os.path.isdir(folder_pred):
            return messagebox.showwarning("Folder Belum Ada", f"Folder '{folder_pred}' belum tersedia.")
        daftar = sorted([f for f in os.listdir(folder_pred) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))])
        if not daftar:
            return messagebox.showinfo("Kosong", f"Tidak ada gambar di folder {folder_pred}.")

        info_map = {(r["Nama File"], r["Model"]): r for r in self.data_hasil}
        win = ctk.CTkToplevel(self.root)
        win.title(f"Galeri — {model_name} ({len(daftar)} foto)")
        win.geometry("1040x680")
        win.configure(fg_color="#F4F6F9")
        win.after(100, win.lift)
        ctk.CTkLabel(win, text=f"Galeri {model_name} ({len(daftar)} foto) — Klik foto untuk zoom", font=self.f_bold).pack(pady=8)

        grid = ctk.CTkScrollableFrame(win, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        grid.columnconfigure((0, 1, 2, 3), weight=1)
        win.thumbs = []
        for idx, nf in enumerate(daftar):
            p, (r, c) = os.path.join(folder_pred, nf), divmod(idx, 4)
            card = ctk.CTkFrame(grid, **CARD)
            card.grid(row=r, column=c, padx=5, pady=5, sticky="n")
            img = Image.open(p)
            img.thumbnail((220, 170), Image.Resampling.LANCZOS)
            thumb = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            win.thumbs.append(thumb)

            rd = info_map.get((nf, model_name))
            sub = f"{rd['Jumlah Bird']} bird • conf {rd['Rata-rata Confidence']}" if rd else "Klik untuk zoom"
            iz = f"{nf} • {model_name}" + (f" • {rd['Jumlah Bird']} bird • Conf: {rd['Rata-rata Confidence']} • {rd['Waktu (ms)']} ms" if rd else "")
            for w in (
                ctk.CTkLabel(card, text="", image=thumb),
                ctk.CTkLabel(card, text=nf, font=self.f_bold, wraplength=210),
                ctk.CTkLabel(card, text=sub, text_color="#64748B"),
            ):
                w.pack(padx=6, pady=2)
                w.bind("<Button-1>", lambda e, path=p, fn=nf, t=iz: self.tampilkan_gambar(win, f"Zoom — {fn} [{model_name}]", t, path))
            card.bind("<Button-1>", lambda e, path=p, fn=nf, t=iz: self.tampilkan_gambar(win, f"Zoom — {fn} [{model_name}]", t, path))

    # 7. Export CSV & Excel
    def simpan_csv(self, path_csv):
        pd.DataFrame(self.data_hasil).to_csv(path_csv, index=False, encoding="utf-8")
        tulis_log(f"EXPORT CSV | Tersimpan: {path_csv}")

    def simpan_excel(self, path_excel):
        with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:
            pd.DataFrame(self.data_hasil).to_excel(writer, sheet_name="Detail per Foto", index=False)
            pd.DataFrame(self.ringkasan_model).to_excel(writer, sheet_name="Ringkasan Model", index=False)
        tulis_log(f"EXPORT EXCEL | Tersimpan: {path_excel}")

    def export_file(self, ext, label, default_file, simpan_fn):
        if not self.data_hasil:
            return messagebox.showinfo("Info", "Belum ada hasil deteksi.")
        path = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[(f"{label} file", f"*{ext}")], initialfile=default_file)
        if path:
            simpan_fn(path)
            messagebox.showinfo("Berhasil", f"{label} berhasil disimpan ke:\n{path}")


# 8. Entry Point Program
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    AplikasiDeteksiBurung(root)
    root.mainloop()
