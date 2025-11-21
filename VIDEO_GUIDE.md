# Panduan Video Processing - Sistem Presensi GKI Karawaci

## 📹 Pengenalan

Sistem presensi GKI Karawaci mendukung dua mode:
1. **Live Camera Mode** - Real-time dari kamera
2. **Video File Mode** - Processing video rekaman

## 🎥 Single Video Processing

### Basic Usage

```bash
# Aktifkan virtual environment
source venv/bin/activate

# Proses video
python 07_main_system_video.py video.mp4
```

### Save Output Video

```bash
# Simpan video dengan annotation (kotak wajah, nama, dll)
python 07_main_system_video.py input.mp4 -o output.mp4
```

### Headless Mode (Tanpa Display)

Berguna untuk server atau processing di background:

```bash
python 07_main_system_video.py video.mp4 --no-display
```

## 📊 Batch Processing Multiple Videos

### Proses Semua Video dalam Folder

```bash
python 09_batch_process_videos.py -d /path/to/videos
```

Dengan output:

```bash
python 09_batch_process_videos.py -d /path/to/videos -o /path/to/output
```

### Proses dari Daftar File

Buat file `video_list.txt`:

```
/home/user/videos/ibadah_01.mp4
/home/user/videos/ibadah_02.mp4
/home/user/videos/ibadah_03.mp4
```

Jalankan:

```bash
python 09_batch_process_videos.py -f video_list.txt -o /path/to/output
```

## 🎯 Use Cases

### 1. Rekaman CCTV Mingguan

```bash
# Proses rekaman CCTV dari minggu ini
python 09_batch_process_videos.py -d /mnt/cctv/2025-11-10 -o /home/attendance/results
```

### 2. Arsip Video Ibadah

```bash
# Proses video ibadah yang sudah direkam
python 07_main_system_video.py ibadah_minggu_2025-11-10.mp4 -o presensi_2025-11-10.mp4
```

### 3. Server Processing (Headless)

```bash
# Di server tanpa GUI
nohup python 07_main_system_video.py video.mp4 --no-display > log.txt 2>&1 &
```

### 4. Cron Job untuk Processing Otomatis

Tambahkan ke crontab:

```bash
# Edit crontab
crontab -e

# Tambahkan (proses setiap Senin jam 1 pagi)
0 1 * * 1 /home/user/pkm/venv/bin/python /home/user/pkm/09_batch_process_videos.py -d /mnt/cctv/weekly
```

## 📝 Output

### 1. Video Output (Jika menggunakan -o)

Video dengan annotation:
- ✅ Kotak hijau untuk wajah dikenali
- 🔴 Kotak merah untuk wajah unknown
- 🟠 Kotak orange saat capturing
- 📛 Label nama dan confidence
- 📊 Progress bar dan info

### 2. CSV Attendance

File `data/attendance.csv` akan diupdate dengan:
- Nama orang yang terdeteksi
- Tanggal dan waktu
- Confidence score

Contoh:

```csv
Nama,Tanggal,Waktu,Confidence
John Doe,2025-11-10,09:15:23,0.892
Jane Smith,2025-11-10,09:16:45,0.915
```

### 3. Unknown Faces

Wajah yang tidak dikenal akan disimpan di `data/unknown/`:

```
data/unknown/
  unknown_0_20251110_091523/
    face_000.jpg
    face_001.jpg
    ...
    face_014.jpg
```

## ⚙️ Optimization Tips

### 1. Skip Frames untuk Video Panjang

Untuk video sangat panjang, proses setiap N frame:

Edit `07_main_system_video.py`, tambahkan skip logic:

```python
FRAME_SKIP = 5  # Process setiap 5 frame

frame_count = 0
while True:
    ret, frame = cap.read()
    frame_count += 1
    
    if frame_count % FRAME_SKIP != 0:
        continue
    
    # ... process frame
```

### 2. Reduce Resolution

Untuk processing lebih cepat:

```python
# Resize frame
frame = cv2.resize(frame, (640, 480))
```

### 3. Adjust Confidence Threshold

Edit `config.py`:

```python
# Lebih strict (kurangi false positive)
FACE_RECOGNITION_THRESHOLD = 0.25

# Lebih lenient (lebih banyak detection)
FACE_RECOGNITION_THRESHOLD = 0.45
```

## 🔍 Troubleshooting

### Video tidak terbuka

```bash
# Cek codec dengan ffprobe
ffprobe video.mp4
```

Jika perlu, convert dulu:

```bash
ffmpeg -i input.avi -c:v libx264 output.mp4
```

### Processing terlalu lambat

1. Gunakan `--no-display` mode
2. Kurangi resolusi video
3. Skip frames (proses setiap N frame)
4. Gunakan YOLO nano (yolov8n)

### Out of memory

1. Process video lebih pendek
2. Reduce resolution
3. Skip frames

## 📊 Monitoring Progress

### Console Output

Script akan menampilkan:

```
Processed: 100/1000 frames (10.0%)
Processed: 200/1000 frames (20.0%)
...
```

### Log File

Redirect output ke file:

```bash
python 07_main_system_video.py video.mp4 --no-display > process.log 2>&1
```

## 🎓 Best Practices

1. **Backup Data**: Selalu backup `data/attendance.csv` sebelum batch processing
2. **Test First**: Test dengan 1 video pendek sebelum batch process
3. **Separate Output**: Gunakan folder output terpisah untuk hasil
4. **Monitor Disk**: Pastikan disk space cukup untuk output video
5. **Regular Training**: Latih ulang model setelah capture wajah baru

## 🆘 Support

Untuk bantuan lebih lanjut, lihat:
- `README.md` - Dokumentasi utama
- `INSTALL.md` - Panduan instalasi
- Tim IT GKI Karawaci

---

**Happy Processing! 🎬**
