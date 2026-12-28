from datetime import datetime

# 1. Identitas Mahasiswa & Waktu Eksekusi Otomatis
NIM = "310124023848"
WAKTU_MULAI = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
print("NIM  :", NIM)
print("Waktu:", WAKTU_MULAI)

import os
import time
import pandas as pd
from ultralytics import YOLO

# 2. Konfigurasi Folder, File Output, & Daftar Model
DEFAULT_FOLDER_FOTO = "foto"
FOLDER_HASIL = "hasil_foto"
FILE_CSV = "hasil_perbandingan_yolo.csv"
FILE_EXCEL = "hasil_perbandingan_yolo.xlsx"
FILE_LOG = "riwayat_log.txt"
EKSTENSI_FOTO = (".jpg", ".jpeg", ".png", ".webp")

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


# 4. Fungsi Export CSV & Excel
def simpan_csv(data_hasil, path_csv=FILE_CSV):
    pd.DataFrame(data_hasil).to_csv(path_csv, index=False, encoding="utf-8")
    tulis_log(f"EXPORT CSV | Tersimpan: {path_csv}")


def simpan_excel(data_hasil, ringkasan_model, path_excel=FILE_EXCEL):
    with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:
        pd.DataFrame(data_hasil).to_excel(writer, sheet_name="Detail per Foto", index=False)
        pd.DataFrame(ringkasan_model).to_excel(writer, sheet_name="Ringkasan Model", index=False)
    tulis_log(f"EXPORT EXCEL | Tersimpan: {path_excel}")


# 5. Proses Utama Deteksi & Perbandingan Model YOLO11n vs YOLO11s
def jalankan_perbandingan(folder, conf, simpan=True, on_status=None, on_baris=None, on_model_selesai=None):
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Folder '{folder}' tidak ditemukan.")

    daftar_foto = sorted([f for f in os.listdir(folder) if f.lower().endswith(EKSTENSI_FOTO)])
    if not daftar_foto:
        raise ValueError("Tidak ada file gambar di folder tersebut.")

    if simpan:
        for dir_simpan in MAP_FOLDER_MODEL.values():
            os.makedirs(dir_simpan, exist_ok=True)

    data_hasil = []
    ringkasan_model = []
    rekap_akhir = []
    total_langkah = len(daftar_foto) * len(DAFTAR_MODEL)
    langkah = 0

    tulis_log(f"MULAI EKSEKUSI | NIM={NIM} | Folder={folder} | Foto={len(daftar_foto)} | Conf={conf}")

    for kode_model, file_weight, label_tampil in DAFTAR_MODEL:
        if on_status:
            on_status(f"Memuat & menjalankan {label_tampil}...")
        model = YOLO(file_weight)
        dir_simpan = MAP_FOLDER_MODEL[kode_model]

        total_bird = 0
        total_ms = 0.0

        for i, nama_file in enumerate(daftar_foto, start=1):
            if on_status:
                on_status(f"{label_tampil} ({i}/{len(daftar_foto)}): {nama_file}")
            path_foto = os.path.join(folder, nama_file)
            kat = kategori_foto(nama_file)

            t0 = time.perf_counter()
            results = model.predict(source=path_foto, conf=conf, save=False, verbose=False)
            waktu_ms = (time.perf_counter() - t0) * 1000
            total_ms += waktu_ms

            if simpan:
                results[0].save(filename=os.path.join(dir_simpan, nama_file))

            bird_confs = [float(b.conf[0]) for b in results[0].boxes if int(b.cls[0]) == 14]
            jml_bird = len(bird_confs)
            avg_conf = sum(bird_confs) / jml_bird if jml_bird > 0 else 0.0
            total_bird += jml_bird

            data_hasil.append({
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
            if on_baris:
                on_baris(baris_ui, langkah / total_langkah)

            print(
                f"[{kode_model}] {i}/{len(daftar_foto)} {nama_file} ({kat}) -> "
                f"{jml_bird} bird (avg_conf: {avg_conf:.2f}), {waktu_ms:.1f}ms"
            )

        rekap = hitung_rekap_kondisi(data_hasil, kode_model)
        rata_ms = total_ms / len(daftar_foto)
        rekap_akhir.append((label_tampil, rekap, rata_ms))

        ringkasan_model.append({
            "Model": kode_model,
            "Total Bird": total_bird,
            "Rata-rata Conf Keseluruhan": round(rekap["all"][0], 2),
            "Rata-rata Conf Dalam Sangkar": round(rekap["dalam"][0], 2),
            "Rata-rata Conf Luar Sangkar": round(rekap["luar"][0], 2),
            "Rata-rata Waktu (ms/foto)": round(rata_ms, 1),
        })

        if on_model_selesai:
            on_model_selesai(kode_model, total_bird, rekap, rata_ms)

        tulis_log(
            f"SELESAI {kode_model} | Total bird: {total_bird} | "
            f"avg conf: {rekap['all'][0]:.2f} | {rata_ms:.1f} ms/foto"
        )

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

    simpan_csv(data_hasil, FILE_CSV)
    simpan_excel(data_hasil, ringkasan_model, FILE_EXCEL)
    print(f"Hasil tersimpan di {FOLDER_HASIL}/ (yolo11n & yolo11s), {FILE_CSV}, dan {FILE_EXCEL}\n")

    return data_hasil, ringkasan_model
