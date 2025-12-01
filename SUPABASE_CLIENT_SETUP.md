# Setup Supabase Client - Academic Attendance System

## ✅ BERHASIL! Database Sudah Terkoneksi

Sistem sekarang menggunakan **Supabase Python Client** yang lebih mudah dan reliable daripada raw PostgreSQL connection.

## 📊 Status Database

**Project:** cioxpsttwaltmiblakrg.supabase.co

**Tables yang tersedia:**
- ✅ `users` (10 records) - Data mahasiswa dan dosen
- ✅ `courses` (6 records) - Mata kuliah
- ✅ `schedules` (11 records) - Jadwal kelas
- ✅ `enrollments` (6 records) - Pendaftaran mahasiswa
- ✅ `attendances` (112 records) - Rekaman kehadiran

**User yang sudah terdaftar:**
- ✅ **Prabowo Subianto**
  - User ID: `01082230015`
  - NIM: `01082230017`
  - Email: gg@gmail.com
  - Role: student

**Jadwal aktif (Tuesday):**
- 07:15-09:45 - Course 77 - GEDUNG B B338
- 10:15-11:55 - Course 78 - GEDUNG B B339
- 13:15-14:55 - Course 78 - GEDUNG B B339

## 🔧 Konfigurasi (.env)

File `.env` sekarang menggunakan format Supabase Client:

```bash
# Supabase Configuration
SUPABASE_URL=https://cioxpsttwaltmiblakrg.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIs...  # anon/public key
```

**Cara mendapatkan credentials:**
1. Buka: https://supabase.com/dashboard/project/cioxpsttwaltmiblakrg
2. Klik **Settings** → **API**
3. Copy **Project URL** → `SUPABASE_URL`
4. Copy **anon public** key → `SUPABASE_KEY`

## 📦 Dependencies

```bash
supabase==2.24.0
websockets==14.1
```

Sudah terinstall di `venv/` dan tercatat di `requirements.txt`.

## 🧪 Testing

### 1. Test Koneksi Supabase

```bash
python test_supabase_client.py
```

**Output sukses:**
```
✓ Supabase client created successfully!
✓ Table 'users' exists (10 records)
✓ FOUND in table 'users': Prabowo Subianto
✓ CONNECTION TEST COMPLETE!
```

### 2. Test Academic DB Manager

```bash
python academic_db_manager.py
```

**Output sukses:**
```
✓ Supabase client connected
✓ Active schedule found: Course 78
✓ User found: Prabowo Subianto
✓ Saved attendance for Prabowo Subianto - Status: late
```

### 3. Run Main System

```bash
python 07_main_system.py
```

Sistem akan:
- Load YOLO face detector ✅
- Load ArcFace recognizer ✅
- Connect ke Supabase database ✅
- Load trained model ✅
- Start camera dan recognize faces ✅

## 📝 Workflow Sistem

1. **Kamera detect wajah** (YOLO)
2. **Recognize identity** (ArcFace)
3. **Get current schedule** (by day & time)
4. **Find user in database** (by full_name)
5. **Check enrollment** (verify student terdaftar di course)
6. **Determine status:**
   - `present` - Datang dalam 15 menit pertama
   - `late` - Datang lebih dari 15 menit
7. **Save to database** (table `attendances`)
8. **Save to CSV** (backup: `data/attendance.csv`)

## 🗂️ File Structure

```
/home/teo/Documents/pkm/
├── .env                              # Supabase credentials
├── requirements.txt                   # Dependencies dengan supabase==2.24.0
│
├── test_supabase_client.py           # ✅ Test koneksi (PASSED)
├── academic_db_manager.py            # ✅ Supabase Client version (ACTIVE)
├── academic_db_manager_old_psycopg2.py  # Backup (old PostgreSQL)
│
├── 07_main_system.py                 # ✅ Main system (FIXED)
├── attendance_manager.py             # Dual storage (CSV + DB)
├── face_detector_yolo.py             # YOLO face detection
├── face_recognizer_arcface.py        # ArcFace recognition
│
└── data/
    ├── face_encodings.pkl            # Trained model (15 embeddings)
    ├── attendance.csv                # CSV backup
    └── faces/
        └── Prabowo Subianto/         # Training photos
```

## 🚀 Next Steps

### 1. Training Model untuk Prabowo

```bash
# Tambahkan foto ke folder
mkdir -p "data/faces/Prabowo Subianto"
# Copy 15-20 foto wajah Prabowo ke folder ini

# Train model
python 08_retrain_model.py

# Verify
python -c "import pickle; data=pickle.load(open('data/face_encodings.pkl','rb')); print('Names:', set(data['names']))"
```

**PENTING:** Nama folder HARUS persis sama dengan `full_name` di database: `"Prabowo Subianto"`

### 2. Testing Recognition

```bash
# Run sistem
python 07_main_system.py

# Expected output saat wajah detected:
# - Show nama: "Prabowo Subianto"
# - Show confidence: 0.XX
# - Save ke database attendances
# - Print: "✓ Saved attendance for Prabowo Subianto - Status: present/late"
```

### 3. Deploy ke Raspberry Pi 5

```bash
# Di laptop (transfer files)
scp -r /home/teo/Documents/pkm pi@raspberrypi:/home/pi/

# Di Raspberry Pi
cd /home/pi/pkm

# Install dependencies
sudo apt-get update
sudo apt-get install -y python3-opencv libopenblas-dev libhdf5-dev

# Setup venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy .env dengan SUPABASE credentials
# Copy face_encodings.pkl (trained model)

# Test
python test_supabase_client.py
python 07_main_system.py
```

## 🔍 Troubleshooting

### Database tidak connect

```bash
# Check credentials
cat .env | grep SUPABASE

# Test connection
python test_supabase_client.py
```

### Tidak ada schedule aktif

Database schedule berdasarkan `day` (Monday-Sunday) dan `time` (HH:MM:SS).

Check schedule untuk hari ini:
```python
python -c "from datetime import datetime; print('Today:', datetime.now().strftime('%A %H:%M'))"
```

### User tidak ditemukan

Nama di folder training HARUS match dengan `full_name` di database (case-insensitive).

Check database:
```bash
python -c "from academic_db_manager import AcademicDBManager; db = AcademicDBManager(); user = db.get_user_by_name('Prabowo Subianto'); print(user)"
```

### Status selalu "late"

System compare current time dengan `start_time` dari schedule.
- Present: dalam 15 menit pertama
- Late: lebih dari 15 menit

Adjust tolerance di `academic_db_manager.py` line 250:
```python
# Late if more than 15 minutes after start time
status = 'late' if time_diff > 15 else 'present'
```

## ✅ Verification Checklist

- [x] Supabase Client installed (v2.24.0)
- [x] Database connected (test_supabase_client.py PASSED)
- [x] Tables exist (users, courses, schedules, enrollments, attendances)
- [x] User "Prabowo Subianto" found in database
- [x] Active schedule detected
- [x] Attendance save working
- [x] Main system running without errors
- [ ] Face training completed (add photos + run 08_retrain_model.py)
- [ ] Recognition testing
- [ ] Deploy to Raspberry Pi

## 📚 API Reference

### AcademicDBManager Methods

```python
db = AcademicDBManager()

# Check connection
if db.is_connected():
    print("Connected!")

# Get current schedule (auto-detect by day & time)
schedule = db.get_current_schedule()
# Returns: {'schedule_id': 139, 'course_id': 78, 'day': 'Tuesday', ...}

# Find user by name
user = db.get_user_by_name("Prabowo Subianto")
# Returns: {'user_id': '01082230015', 'full_name': 'Prabowo Subianto', ...}

# Save attendance
result = db.save_attendance("Prabowo Subianto")
# Returns: {'success': True, 'action': 'created', 'status': 'present', ...}

# Get today's attendances
attendances = db.get_today_attendances()
```

## 🎉 Summary

**System Status: ✅ READY**

- Database: **Connected** via Supabase Client
- User Data: **Available** (Prabowo Subianto)
- Schedules: **Active** (Tuesday 3 sessions)
- Face Recognition: **Ready** (need training)
- Main System: **Running** without errors

**Next Action:** Add photos to `data/faces/Prabowo Subianto/` and run `python 08_retrain_model.py`
