# 📑 INDEX - Panduan Navigasi Cepat

## 🚀 Mulai Cepat

**Baru pertama kali?** → Baca [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) bagian "QUICK START"

**Sudah setup?** → Baca [RINGKASAN.txt](RINGKASAN.txt) untuk command cepat

## 📚 Semua Dokumentasi

| File | Kapan Dibaca | Isi |
|------|-------------|-----|
| **README.md** | Pertama kali lihat project | Overview singkat, quick start |
| **RINGKASAN.txt** | Setiap hari (reference cepat) | Command cepat, troubleshooting cepat |
| **PANDUAN_LENGKAP.md** | Setup awal & belajar sistem | Tutorial lengkap step-by-step ⭐ |
| **INSTALL.md** | Saat instalasi pertama kali | Instalasi dependencies detail |
| **VIDEO_GUIDE.md** | Saat proses video | Panduan khusus video processing |
| **INDEX.md** | File ini | Navigasi ke dokumentasi lain |

## 🎯 Saya Mau...

### "Jalankan sistem untuk pertama kali"
1. Baca: [INSTALL.md](INSTALL.md) - Install dependencies
2. Baca: [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) bagian "Setup Awal"
3. Jalankan: `bash 00_setup_venv.sh`

### "Proses video rekaman ibadah"
1. Baca: [RINGKASAN.txt](RINGKASAN.txt) - Lihat command cepat
2. Jalankan: `python 07_main_system_video.py rekaman.mp4 -o hasil.mp4`
3. Detail: [VIDEO_GUIDE.md](VIDEO_GUIDE.md)

### "Tambah wajah baru ke sistem"
1. Baca: [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) bagian "Skenario 2"
2. Jalankan: `python 08_retrain_model.py`

### "Wajah tidak dikenali padahal sudah di-train"
1. Baca: [RINGKASAN.txt](RINGKASAN.txt) bagian "TROUBLESHOOTING"
2. Edit: `config.py` → turunkan threshold
3. Detail: [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) bagian "Troubleshooting"

### "Lihat hasil presensi"
1. Buka: `data/attendance.csv` dengan Excel/LibreOffice
2. Atau: `cat data/attendance.csv` di terminal

### "Atur sensitivity deteksi/pengenalan"
1. Edit file: `config.py`
2. Panduan: [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) bagian "Konfigurasi"

## 🔍 Cari Informasi Spesifik

| Topik | Lihat File | Bagian |
|-------|-----------|--------|
| Instalasi awal | INSTALL.md | - |
| Quick start command | RINGKASAN.txt | "CARA PAKAI" |
| Setup environment | PANDUAN_LENGKAP.md | "Setup Awal" |
| Proses video | VIDEO_GUIDE.md | - |
| Batch processing | PANDUAN_LENGKAP.md | "Batch Processing" |
| Training model | PANDUAN_LENGKAP.md | "Training Model" |
| Konfigurasi threshold | PANDUAN_LENGKAP.md | "Konfigurasi" |
| Error fixing | PANDUAN_LENGKAP.md | "Troubleshooting" |
| Workflow mingguan | RINGKASAN.txt | "WORKFLOW MINGGUAN" |
| Struktur folder | PANDUAN_LENGKAP.md | "Struktur Folder" |

## 📁 File Program

| Kategori | Files | Keterangan |
|----------|-------|------------|
| **Setup Awal** | 00_setup_venv.sh<br>01_setup_directories.py | Jalankan sekali saat setup |
| **Program Utama** | 07_main_system.py<br>07_main_system_video.py<br>08_retrain_model.py<br>09_batch_process_videos.py | Yang sering dipakai ⭐ |
| **Modul Sistem** | config.py<br>face_*.py<br>attendance_manager.py<br>unknown_face_collector.py | Core system (jangan dihapus) |
| **Test/Debug** | 02_*.py - 06_*.py | Opsional, untuk testing |

## 💡 Tips Navigasi

- **Bingung mulai dari mana?** → Baca README.md dulu
- **Mau command cepat?** → Buka RINGKASAN.txt
- **Mau belajar detail?** → Baca PANDUAN_LENGKAP.md
- **Ada error?** → Cek PANDUAN_LENGKAP.md bagian Troubleshooting

## 🔄 Update Log

| Versi | Tanggal | Perubahan |
|-------|---------|-----------|
| 1.0 | 21 Nov 2025 | Dokumentasi lengkap pertama kali |

---

**Rekomendasi:** Bookmark file **RINGKASAN.txt** untuk akses cepat command sehari-hari!
