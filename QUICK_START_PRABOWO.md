# 🎯 Quick Setup Guide - Prabowo Subianto

Panduan cepat untuk setup sistem presensi dengan data real dari database Anda.

## 📊 Data yang Sudah Ada di Database

### **User:**
- **user_id**: `01082230015`
- **full_name**: `Prabowo Subianto`
- **NIM**: `01082230017`
- **email**: `gg@gmail.com`
- **role**: `student`

### **Enrollments (course yang diambil):**
- Course ID: 77, 78, 79, 80, 81

### **Schedules:**
- **Tuesday 07:15-09:45** → Course 77 (GEDUNG B B338)
- **Tuesday 10:15-11:55** → Course 78 (GEDUNG B B339)
- **Thursday 07:15-09:45** → Course 79 (GEDUNG B B342)
- **Thursday 10:00-11:40** → Course 79 (GEDUNG B B342)
- **Friday 07:15-09:45** → Course 80 (GEDUNG B B342)

### **Sample Attendance Records:**
- 2024-08-13: present
- 2024-08-20: present
- 2024-08-27: late
- dll.

---

## 🚀 Setup Steps

### **1. Setup Database Connection**

Edit file `.env`:
```bash
nano .env
```

Isi dengan connection string database Anda:
```env
DATABASE_URL=postgresql://user:password@host:port/database
```

**Contoh:**
```env
# PostgreSQL lokal
DATABASE_URL=postgresql://postgres:mypassword@localhost:5432/academic_db

# Supabase
DATABASE_URL=postgresql://postgres.xxx:PASSWORD@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres
```

### **2. Verifikasi Database**

```bash
source venv/bin/activate
python verify_academic_setup.py
```

Output yang diharapkan:
```
✓ Database connected successfully
✓ Found 1 student(s)
  - Prabowo Subianto (NIM: 01082230017, ID: 01082230015)
✓ Active schedule found! (jika ada jadwal saat ini)
```

### **3. Siapkan Foto untuk Training**

**PENTING:** Nama folder **HARUS SAMA PERSIS** dengan `full_name` di database!

```bash
# Buat folder dengan nama yang SAMA PERSIS
mkdir -p "data/faces/Prabowo Subianto"

# Copy foto-foto wajah ke folder ini
# Minimal 15-20 foto dengan variasi angle
```

**Struktur folder:**
```
data/faces/
└── Prabowo Subianto/          ← Nama HARUS sama dengan database!
    ├── 001.jpg
    ├── 002.jpg
    ├── 003.jpg
    ├── ...
    └── 020.jpg
```

**Tips foto:**
- Resolusi minimal 640x480
- Pencahayaan yang baik
- Variasi angle: depan, kiri kanan, senyum, serius
- Background berbeda-beda
- Hindari foto blur atau gelap

### **4. Training Model**

```bash
source venv/bin/activate
python 08_retrain_model.py
```

Output yang diharapkan:
```
Processing data/faces/Prabowo Subianto
✓ Processed 20 embeddings dari Prabowo Subianto
✓ Total embeddings: 20
✓ Model tersimpan: data/face_encodings.pkl
```

### **5. Test Recognition (Optional)**

```bash
source venv/bin/activate
python -c "
from face_recognizer_arcface import ArcFaceRecognizer
import cv2

recognizer = ArcFaceRecognizer()
recognizer.load_model()

print('✓ Model loaded')
print(f'Known people: {recognizer.get_person_count()}')
print(f'Names: {set(recognizer.known_names)}')
"
```

### **6. Verifikasi Ulang**

```bash
python verify_academic_setup.py
```

Pastikan output menunjukkan:
```
✓ Database: Connected
✓ Active Schedule: [course_code] - [course_name]
✓ Face Recognition Model: Loaded
✓ 'Prabowo Subianto' match dengan database

🚀 SISTEM SIAP DIJALANKAN!
```

### **7. Jalankan Sistem**

```bash
source venv/bin/activate
python 07_main_system.py
```

**Cara Kerja:**
1. Sistem akan auto-detect jadwal yang sedang berlangsung (hari + waktu)
2. Kamera detect wajah → recognize sebagai "Prabowo Subianto"
3. Cari user di database dengan `full_name = 'Prabowo Subianto'`
4. Cari enrollment di course yang sedang aktif
5. Simpan/update attendance:
   - **present**: jika dalam 15 menit pertama (misal jadwal 07:15, datang sebelum 07:30)
   - **late**: jika lebih dari 15 menit (misal datang jam 07:35)

---

## 🧪 Testing Workflow

### **Simulasi Tuesday 08:00 (dalam jadwal 07:15-09:45)**

1. Sistem detect schedule_id 129 (Course 77, Tuesday 07:15-09:45)
2. Wajah terdeteksi → recognized as "Prabowo Subianto"
3. Query database:
   ```sql
   SELECT user_id FROM users WHERE full_name = 'Prabowo Subianto'
   -- Result: 01082230015
   ```
4. Query enrollment:
   ```sql
   SELECT enrollment_id FROM enrollments 
   WHERE user_id = '01082230015' AND course_id = 77
   -- Result: 53
   ```
5. Check existing attendance:
   ```sql
   SELECT * FROM attendances 
   WHERE enrollment_id = 53 
     AND schedule_id = 129 
     AND attendance_date = CURRENT_DATE
   ```
6. Insert/Update attendance:
   ```sql
   -- Jika belum ada
   INSERT INTO attendances 
   (enrollment_id, schedule_id, attendance_date, status, recorded_at)
   VALUES (53, 129, '2025-11-25', 'late', NOW())
   
   -- Jika sudah ada (update jika status lebih baik)
   UPDATE attendances SET status = 'present', recorded_at = NOW()
   WHERE attendance_id = [id]
   ```

### **Cek Hasil di Database**

```sql
-- Lihat attendance hari ini
SELECT 
    a.attendance_id,
    u.full_name,
    u.nim,
    c.course_code,
    a.status,
    a.recorded_at
FROM attendances a
JOIN enrollments e ON a.enrollment_id = e.enrollment_id
JOIN users u ON e.user_id = u.user_id
JOIN schedules s ON a.schedule_id = s.schedule_id
JOIN courses c ON s.course_id = c.course_id
WHERE a.attendance_date = CURRENT_DATE
  AND u.user_id = '01082230015';
```

Expected output:
```
| attendance_id | full_name        | nim         | course_code | status  | recorded_at         |
|---------------|------------------|-------------|-------------|---------|---------------------|
| 228           | Prabowo Subianto | 01082230017 | CS101       | late    | 2025-11-25 08:00:00 |
```

---

## 🔧 Troubleshooting

### **Error: User tidak ditemukan**
```
✗ User tidak ditemukan: Prabowo Subianto
```

**Penyebab:** Nama folder tidak match dengan database

**Solusi:**
```bash
# Cek nama di database
psql -d academic_db -c "SELECT user_id, full_name FROM users WHERE user_id = '01082230015';"

# Rename folder jika perlu
mv "data/faces/prabowo subianto" "data/faces/Prabowo Subianto"

# Retrain model
python 08_retrain_model.py
```

### **Error: Tidak ada jadwal aktif**
```
✗ Tidak ada jadwal aktif saat ini
```

**Penyebab:** Sistem dijalankan di luar jam jadwal

**Solusi:** Jalankan saat ada jadwal (Tuesday/Thursday/Friday pagi)

**Debug:**
```sql
-- Cek jadwal hari ini
SELECT * FROM schedules 
WHERE day = TO_CHAR(CURRENT_DATE, 'Day')
  AND start_time <= CURRENT_TIME 
  AND end_time >= CURRENT_TIME;
```

### **Error: Enrollment tidak ditemukan**
```
✗ Prabowo Subianto tidak terdaftar di [course_code]
```

**Penyebab:** User belum enrolled di course yang sedang aktif

**Solusi:**
```sql
-- Tambah enrollment
INSERT INTO enrollments (user_id, course_id) 
VALUES ('01082230015', [course_id]);
```

### **Wajah tidak terdeteksi**
**Solusi:**
- Pastikan pencahayaan cukup
- Wajah menghadap kamera
- Jarak 50cm-2m dari kamera
- Cek camera dengan: `ls /dev/video*`

---

## 📊 Monitoring

### **Check Attendance Summary**
```bash
source venv/bin/activate
python -c "
from academic_db_manager import AcademicDBManager
manager = AcademicDBManager()
summary = manager.get_attendance_summary()
print(f'Total hadir hari ini: {len(summary)} orang')
for att in summary:
    print(f'{att[\"full_name\"]}: {att[\"status\"]}')
"
```

### **Export Attendance CSV**
```bash
# Lihat data attendance.csv
tail -10 data/attendance.csv
```

---

## ✅ Checklist

- [ ] Database connection working (`verify_academic_setup.py`)
- [ ] User "Prabowo Subianto" ada di database
- [ ] Folder `data/faces/Prabowo Subianto/` dengan minimal 15 foto
- [ ] Model di-training (`08_retrain_model.py`)
- [ ] Nama di model match dengan database
- [ ] Ada jadwal aktif (Tuesday/Thursday/Friday pagi)
- [ ] Enrollment sudah ada untuk course yang aktif
- [ ] Camera working (`ls /dev/video*`)

Jika semua checklist ✓, sistem siap dijalankan! 🚀

---

**Next Steps:**
1. `python verify_academic_setup.py` → Pastikan semua ✓
2. `python 07_main_system.py` → Jalankan sistem
3. Wajah terdeteksi → Auto save ke database

Good luck! 🎓
