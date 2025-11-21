# Sistem Presensi Otomatis GKI Karawaci 🎯# Sistem Presensi Otomatis GKI Karawaci



Sistem presensi berbasis pengenalan wajah menggunakan **YOLOv8-face** dan **ArcFace**.Sistem presensi otomatis berbasis pengenalan wajah yang dioptimalkan untuk Raspberry Pi.



## ⚡ Quick Start## 🎯 Fitur



```bash- ✅ Deteksi dan pengenalan wajah real-time

# 1. Setup (sekali saja)- ✅ Auto-capture wajah tidak dikenal (15 frame)

bash 00_setup_venv.sh- ✅ Model ringan dan cepat untuk Raspberry Pi

source venv/bin/activate- ✅ Pencatatan presensi otomatis dengan cooldown

python 01_setup_directories.py- ✅ Statistik kehadiran harian

- ✅ Sistem retrain model yang mudah

# 2. Proses video

python 07_main_system_video.py rekaman.mp4 -o hasil.mp4## 📋 Persyaratan Sistem



# 3. Training (untuk kenali wajah)### Hardware

python 08_retrain_model.py- Raspberry Pi 3/4 atau komputer dengan webcam

- Kamera USB atau kamera Raspberry Pi

# 4. Jalankan lagi, wajah sudah dikenali!- Minimal 2GB RAM (4GB recommended)

python 07_main_system_video.py rekaman2.mp4 -o hasil2.mp4

```### Software

- Python 3.7+

## 📚 Dokumentasi Lengkap- OpenCV

- YOLOv8 (Ultralytics)

**BACA INI:** [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) ⭐- InsightFace (ArcFace)

- PyTorch CPU

File lainnya:

- [INSTALL.md](INSTALL.md) - Panduan instalasi detail## 🚀 Instalasi

- [VIDEO_GUIDE.md](VIDEO_GUIDE.md) - Panduan video processing

### Metode 1: Automatic Setup (Recommended)

## 🎯 Fitur Utama

```bash

✅ **Live Camera** - Presensi real-time  # Jalankan script setup

✅ **Video Processing** - Proses rekaman ibadah  chmod +x 00_setup_venv.sh

✅ **Auto-Capture** - Otomatis simpan wajah baru  ./00_setup_venv.sh

✅ **Auto-Training** - Mudah tambah orang baru  

✅ **CSV Export** - Data presensi ke Excel  # Aktivasi virtual environment

✅ **Batch Processing** - Proses banyak video sekaligus  source venv/bin/activate

```

## 📁 Program Utama

### Metode 2: Manual Setup

| File | Fungsi | Cara Pakai |

|------|--------|------------|```bash

| `07_main_system.py` | Live camera presensi | `python 07_main_system.py` |# 1. Install python3-venv

| `07_main_system_video.py` | Proses video rekaman | `python 07_main_system_video.py video.mp4 -o output.mp4` |sudo apt install python3-venv python3-full

| `08_retrain_model.py` | Training model | `python 08_retrain_model.py` |

| `09_batch_process_videos.py` | Batch processing | `python 09_batch_process_videos.py` |# 2. Buat virtual environment

python3 -m venv venv

## 🔧 Konfigurasi Cepat

# 3. Aktivasi virtual environment

Edit file `config.py`:source venv/bin/activate



```python# 4. Install dependencies

YOLO_CONFIDENCE = 0.5              # Deteksi wajah (0.3-0.7)pip install -r requirements.txt

FACE_RECOGNITION_THRESHOLD = 0.45  # Pengenalan (0.35-0.60)```

FRAMES_TO_CAPTURE = 15             # Jumlah foto training

```**Catatan:** Instalasi memakan waktu 10-30 menit tergantung sistem.



## 📊 Output## 📁 Struktur File



- **Presensi:** `data/attendance.csv` (bisa dibuka Excel)```

- **Wajah baru:** `data/unknown/` (otomatis ter-capture)00_setup_venv.sh                  # Script setup virtual environment

- **Model:** `data/face_encodings.pkl` (wajah terlatih)01_setup_directories.py           # Setup folder sistem

- **Video:** File output dengan label nama02_face_detector_yolo.py          # Modul deteksi wajah (YOLO)

03_face_encoder_arcface.py        # Modul training model (ArcFace)

## 🐛 Troubleshooting04_face_recognizer_arcface.py     # Modul pengenalan wajah (ArcFace)

05_attendance_manager.py          # Modul manajemen presensi

**Wajah tidak dikenali padahal sudah di-train?**06_unknown_face_collector.py      # Modul capture wajah unknown

```bash07_main_system_yolo.py            # Sistem utama - KAMERA LIVE

# Turunkan threshold di config.py07_main_system_video.py           # Sistem utama - VIDEO FILE

FACE_RECOGNITION_THRESHOLD = 0.35  # atau 0.4008_retrain_model.py               # Script retrain model

# Lalu jalankan ulang

python 08_retrain_model.pyconfig.py                         # Konfigurasi sistem

```requirements.txt                  # Dependencies Python



**Error "No module named..."?**data/

```bash  faces/                     # Dataset wajah (untuk training)

source venv/bin/activate    nama_orang_1/

pip install -r requirements.txt      foto1.jpg

```      foto2.jpg

    nama_orang_2/

**Lihat [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md) untuk solusi lengkap!**      foto1.jpg

  unknown/                   # Wajah unknown yang di-capture

## 📞 Support  face_encodings.pkl         # Model terlatih

  attendance.csv             # Data presensi

- Dokumentasi: Lihat folder ini```

- Issues: Baca PANDUAN_LENGKAP.md bagian Troubleshooting

## 📖 Cara Penggunaan

---

### Step 0: Aktivasi Virtual Environment

**Versi:** 1.0  

**Update:** 21 November 2025**PENTING:** Selalu aktifkan virtual environment sebelum menjalankan script!


```bash
source venv/bin/activate
```

### Step 1: Setup Direktori

```bash
python 01_setup_directories.py
```

### Step 2: Tambahkan Data Wajah

Buat folder untuk setiap orang di `data/faces/` dan tambahkan foto-foto mereka:

```
data/faces/
  John_Doe/
    foto1.jpg
    foto2.jpg
    foto3.jpg
  Jane_Smith/
    foto1.jpg
    foto2.jpg
```

**Tips untuk foto yang baik:**
- Minimal 3-5 foto per orang
- Berbagai sudut dan ekspresi
- Pencahayaan yang cukup
- Resolusi minimal 300x300 pixel
- Hanya satu wajah per foto

### Step 3: Training Model

```bash
python 03_face_encoder_arcface.py
```

Script ini akan:
- Memproses semua foto di `data/faces/`
- Membuat embedding ArcFace untuk setiap wajah
- Menyimpan model ke `data/face_encodings.pkl`

### Step 4: Test Pengenalan (Opsional)

```bash
# Test deteksi wajah YOLO
python 02_face_detector_yolo.py

# Test pengenalan wajah ArcFace
python 04_face_recognizer_arcface.py

# Test capture unknown
python 06_unknown_face_collector.py
```

### Step 5: Jalankan Sistem Utama

**A. Untuk Kamera Live:**

```bash
python 07_main_system_yolo.py
```

**Kontrol:**
- `q` - Keluar dari sistem
- `s` - Tampilkan statistik hari ini

**B. Untuk Video File:**

```bash
# Basic - proses video dan tampilkan
python 07_main_system_video.py video.mp4

# Simpan hasil ke output video
python 07_main_system_video.py video.mp4 -o output.mp4

# Headless mode (tanpa display, untuk server)
python 07_main_system_video.py video.mp4 --no-display
```

**Kontrol (video mode):**
- `q` - Berhenti processing
- `s` - Tampilkan statistik

### Step 6: Retrain Model (Jika Ada Wajah Baru)

Ketika sistem mendeteksi wajah yang tidak dikenal, ia akan otomatis mengambil 15 frame dan menyimpannya di `data/unknown/`.

Untuk melatih ulang model dengan wajah baru:

```bash
python 08_retrain_model.py
```

Script ini akan:
1. Memproses folder di `data/unknown/`
2. Meminta Anda memberi nama pada wajah baru
3. Memindahkan ke `data/faces/`
4. Melatih ulang model

## ⚙️ Konfigurasi

Edit `config.py` untuk menyesuaikan pengaturan:

### Model YOLO

```python
# Untuk Raspberry Pi (paling ringan)
YOLO_MODEL = "yolov8n-face.pt"  # nano version

# Untuk akurasi lebih tinggi (komputer lebih powerful)
YOLO_MODEL = "yolov8s-face.pt"  # small version
YOLO_MODEL = "yolov8m-face.pt"  # medium version
```

### Threshold Recognition

```python
# Untuk lebih strict (mengurangi false positive)
FACE_RECOGNITION_THRESHOLD = 0.25

# Untuk lebih lenient (lebih mudah recognize)
FACE_RECOGNITION_THRESHOLD = 0.45
```

### Pengaturan Capture

```python
FRAMES_TO_CAPTURE = 15        # Jumlah frame untuk wajah baru
CAPTURE_INTERVAL = 5          # Ambil setiap 5 frame (untuk variasi)
MIN_FRAMES_FOR_TRAINING = 10  # Minimum frame yang valid
```

### Pengaturan Presensi

```python
ATTENDANCE_COOLDOWN = 3600  # 1 jam (dalam detik)
```

## 📊 Data Presensi

Data presensi disimpan di `data/attendance.csv` dengan format:

```csv
Nama,Tanggal,Waktu,Confidence
John Doe,2025-11-12,08:30:15,0.850
Jane Smith,2025-11-12,08:31:22,0.923
```

## 🔧 Troubleshooting

### Kamera tidak terdeteksi

```python
# Coba ubah CAMERA_INDEX di config.py
CAMERA_INDEX = 0  # Coba 0, 1, atau 2
```

### Deteksi lambat di Raspberry Pi

```python
# Turunkan resolusi
FRAME_WIDTH = 480
FRAME_HEIGHT = 360

# Atau tingkatkan CAPTURE_INTERVAL
CAPTURE_INTERVAL = 10
```

### Pengenalan tidak akurat

```python
# Turunkan threshold (lebih strict)
FACE_RECOGNITION_THRESHOLD = 0.4

# Atau tambah foto training
# Tambahkan lebih banyak foto per orang di data/faces/
```

### Error saat install PyTorch

Untuk Raspberry Pi, pastikan menggunakan CPU version:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### Error "externally-managed-environment"

Gunakan virtual environment (sudah dicakup di script setup):

```bash
python3 -m venv venv
source venv/bin/activate
```

## 📝 Tips Optimasi untuk Raspberry Pi

1. **Gunakan Raspberry Pi 4** dengan minimal 2GB RAM
2. **Overclock** (opsional, pastikan pendinginan cukup)
3. **Gunakan kamera Raspberry Pi** official (lebih stabil)
4. **Nonaktifkan GUI** saat produksi (jalankan di terminal)
5. **Matikan aplikasi lain** yang tidak diperlukan

## 🎓 Cara Kerja Sistem

1. **Deteksi Wajah**: Sistem mendeteksi wajah menggunakan **YOLOv8** (ultra-fast & accurate)
2. **Ekstraksi Fitur**: Menggunakan **ArcFace** untuk membuat embedding 512-d
3. **Pengenalan**: Membandingkan embedding dengan database menggunakan cosine similarity
4. **Jika Dikenal**: Catat presensi (dengan cooldown)
5. **Jika Tidak Dikenal**: 
   - Mulai capture otomatis
   - Ambil 15 frame dengan interval
   - Simpan ke `data/unknown/`
   - Notifikasi untuk retrain model

## 🚀 Keunggulan YOLO + ArcFace

✅ **Lebih Ringan**: YOLO lebih efisien dari dlib HOG/CNN
✅ **Lebih Cepat**: 2-3x lebih cepat di Raspberry Pi
✅ **Lebih Akurat**: ArcFace state-of-the-art untuk face recognition
✅ **Real-time**: Bisa mencapai 15-20 FPS di Raspberry Pi 4
✅ **Robust**: Tahan terhadap variasi pose, pencahayaan, dan ekspresi
✅ **Fleksibel**: Support kamera live dan video file

## 🎬 Mode Video

Sistem juga bisa memproses video rekaman:

### Single Video

```bash
# Proses video rekaman ibadah
python 07_main_system_video.py rekaman_ibadah_minggu.mp4

# Simpan hasil dengan annotation
python 07_main_system_video.py rekaman_ibadah_minggu.mp4 -o hasil_presensi.mp4
```

### Batch Processing

```bash
# Proses semua video dalam folder
python 09_batch_process_videos.py -d /path/to/videos -o /path/to/output

# Proses dari daftar file
python 09_batch_process_videos.py -f video_list.txt -o /path/to/output
```

**Use Cases:**
- 📹 Proses rekaman CCTV untuk absensi
- 🎥 Review video ibadah minggu lalu
- 📊 Batch processing multiple videos sekaligus
- 🖥️ Headless mode untuk server processing
- 🗂️ Processing arsip video secara otomatis

## 📄 Lisensi

Sistem ini dibuat untuk GKI Karawaci. Silakan gunakan dan modifikasi sesuai kebutuhan.

## 🤝 Kontribusi

Untuk perbaikan atau penambahan fitur, silakan hubungi tim IT GKI Karawaci.

## 📞 Support

Jika mengalami kendala, hubungi:
- Tim IT GKI Karawaci
- Email: [email protected]

---

**Dibuat dengan ❤️ untuk GKI Karawaci**
