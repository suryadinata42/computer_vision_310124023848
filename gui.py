import os
import threading
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
from PIL import Image

import model


# 1. Kelas Utama Antarmuka GUI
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

    def ubah_status(self, teks):
        self.lbl_status.configure(text=teks)

    def bersihkan_tabel(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def tambah_baris_dan_progres(self, baris_ui, progres):
        self.tree.insert("", "end", values=baris_ui)
        self.progress.set(progres)

    def perbarui_kartu(self, kode_model, total_bird, rekap, rata_ms):
        lbl_val, lbl_sub = self.kartu_stat[kode_model]
        lbl_val.configure(text=f"{total_bird} bird  •  conf {rekap['all'][0]:.2f}")
        lbl_sub.configure(text=f"Dalam: {rekap['dalam'][0]:.2f} | Luar: {rekap['luar'][0]:.2f} | {rata_ms:.1f} ms/foto")

    def selesai_proses(self, pesan):
        self.lbl_status.configure(text=pesan)
        self.btn_jalan.configure(state="normal", text="▶  Jalankan Perbandingan")

    # 3. Preview Gambar & Galeri Model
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
        path_gambar = os.path.join(model.MAP_FOLDER_MODEL.get(model_name, ""), nama_file)

        if not os.path.exists(path_gambar):
            messagebox.showwarning("Tidak Ditemukan", f"File hasil tidak ditemukan:\n{path_gambar}")
            return

        info = f"{nama_file} ({kat})  •  {model_name}  •  {jml_bird} bird  •  Conf: {avg_conf}  •  {waktu_ms} ms"
        self.tampilkan_gambar(self.root, f"Preview — {nama_file} [{model_name}]", info, path_gambar)

    def buka_galeri_model(self, model_name):
        folder_pred = model.MAP_FOLDER_MODEL.get(model_name, "")
        if not os.path.isdir(folder_pred):
            messagebox.showwarning("Folder Belum Ada", f"Folder '{folder_pred}' belum tersedia.")
            return

        daftar_file = sorted([f for f in os.listdir(folder_pred) if f.lower().endswith(model.EKSTENSI_FOTO)])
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

    # 4. Export Manual CSV & Excel
    def export_csv(self):
        if not self.data_hasil:
            messagebox.showinfo("Info", "Belum ada hasil deteksi.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile=model.FILE_CSV)
        if path:
            model.simpan_csv(self.data_hasil, path)
            messagebox.showinfo("Berhasil", f"CSV berhasil disimpan ke:\n{path}")

    def export_excel(self):
        if not self.data_hasil:
            messagebox.showinfo("Info", "Belum ada hasil deteksi.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel file", "*.xlsx")], initialfile=model.FILE_EXCEL)
        if path:
            model.simpan_excel(self.data_hasil, self.ringkasan_model, path)
            messagebox.showinfo("Berhasil", f"Excel berhasil disimpan ke:\n{path}")


# 5. Entry Point Program
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = AplikasiDeteksiBurung(root)
    root.mainloop()
