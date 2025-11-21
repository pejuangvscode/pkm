# Panduan Instalasi Sistem Presensi GKI Karawaci

## Untuk Ubuntu/Debian (termasuk Raspberry Pi OS)

### Masalah: externally-managed-environment

Jika Anda mendapat error ini saat menjalankan `pip install`:

```
error: externally-managed-environment
```

**Solusi: Gunakan Virtual Environment (RECOMMENDED)**

### Quick Start

```bash
# 1. Jalankan script setup otomatis
chmod +x 00_setup_venv.sh
./00_setup_venv.sh

# 2. Aktivasi virtual environment
source venv/bin/activate

# 3. Mulai menggunakan sistem
python 01_setup_directories.py
```

### Manual Setup

Jika script otomatis gagal, ikuti langkah manual:

```bash
# 1. Install python3-venv jika belum ada
sudo apt update
sudo apt install -y python3-venv python3-full

# 2. Buat virtual environment
python3 -m venv venv

# 3. Aktivasi virtual environment
source venv/bin/activate

# 4. Upgrade pip
pip install --upgrade pip

# 5. Install dependencies satu per satu
pip install opencv-python
pip install numpy
pip install pillow
pip install ultralytics

# 6. Install PyTorch (CPU version untuk Raspberry Pi)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# 7. Install InsightFace
pip install insightface onnxruntime
```

## Setiap Kali Ingin Menggunakan Sistem

**PENTING:** Selalu aktifkan virtual environment terlebih dahulu!

```bash
# Aktivasi virtual environment
source venv/bin/activate

# Kemudian jalankan script Python
python 07_main_system_yolo.py
```

## Keluar dari Virtual Environment

```bash
deactivate
```

## Troubleshooting

### 1. Command 'python' not found

Gunakan `python3`:
```bash
python3 -m venv venv
```

### 2. Instalasi PyTorch gagal

Untuk Raspberry Pi, gunakan versi CPU:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### 3. Error saat install opencv-python

Install dependencies sistem:
```bash
sudo apt install -y python3-opencv libopencv-dev
```

### 4. Memori habis saat instalasi

Untuk Raspberry Pi, tingkatkan swap:
```bash
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# Ubah CONF_SWAPSIZE=100 menjadi CONF_SWAPSIZE=2048
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

## Verifikasi Instalasi

```bash
# Aktivasi venv
source venv/bin/activate

# Test import
python -c "import cv2; print('OpenCV:', cv2.__version__)"
python -c "import torch; print('PyTorch:', torch.__version__)"
python -c "import ultralytics; print('YOLO: OK')"
python -c "import insightface; print('InsightFace: OK')"
```

Jika semua berhasil, Anda siap menggunakan sistem!

## Perintah Lengkap

```bash
# Setup (hanya sekali)
chmod +x 00_setup_venv.sh
./00_setup_venv.sh

# Setiap kali menggunakan
source venv/bin/activate
python 01_setup_directories.py      # Setup folder
python 03_face_encoder_arcface.py   # Training model
python 07_main_system_yolo.py       # Jalankan sistem

# Keluar
deactivate
```
