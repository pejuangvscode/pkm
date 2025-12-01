# 📚 Panduan Setup - Sistem Presensi Akademik

Sistem presensi otomatis menggunakan face recognition untuk kampus/universitas.

## 🎯 Arsitektur Sistem

### **Schema Database:**
- **users**: Data mahasiswa & dosen (user_id, full_name, nim, email, role)
- **courses**: Mata kuliah (course_id, course_code, course_name, lecturer_id)
- **schedules**: Jadwal kuliah (schedule_id, course_id, day, start_time, end_time, room)
- **enrollments**: Pendaftaran mahasiswa di mata kuliah
- **attendances**: Record kehadiran (enrollment_id, schedule_id, attendance_date, status)

### **Workflow:**
1. Sistem deteksi wajah dengan camera
2. Recognize wajah → dapatkan `full_name`
3. Cari user di database berdasarkan `full_name`
4. Dapatkan jadwal yang sedang berlangsung (berdasarkan hari & waktu)
5. Cek enrollment user di course tersebut
6. Simpan/update attendance dengan status:
   - **present**: Tepat waktu
   - **late**: Telat >15 menit dari jadwal mulai
   - **absent**: Tidak hadir (manual mark)

## 🚀 Setup Database

### **1. Buat Database di PostgreSQL atau Supabase**

#### **Opsi A: PostgreSQL Lokal**
```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Login sebagai postgres user
sudo -u postgres psql

# Buat database
CREATE DATABASE academic_attendance;

# Buat user
CREATE USER attendance_user WITH PASSWORD 'your_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE academic_attendance TO attendance_user;

# Exit
\q
```

#### **Opsi B: Supabase (Cloud)**
1. Buka [supabase.com](https://supabase.com)
2. Buat project baru
3. Catat **connection pooler string** dari Settings → Database
4. Format: `postgresql://postgres.xxx:password@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres`

### **2. Jalankan SQL Schema**

```bash
# Untuk PostgreSQL lokal
psql -U attendance_user -d academic_attendance -f academic_database_schema.sql

# Untuk Supabase
# 1. Buka Supabase Dashboard → SQL Editor
# 2. Copy-paste isi file academic_database_schema.sql
# 3. Run SQL
```

### **3. Setup Environment Variables**

```bash
# Copy template .env
cp .env.academic .env

# Edit .env
nano .env
```

Isi file `.env`:
```env
# PostgreSQL lokal
DATABASE_URL=postgresql://attendance_user:your_password@localhost:5432/academic_attendance

# Atau Supabase
DATABASE_URL=postgresql://postgres.xxx:PASSWORD@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres
```

## 📋 Setup Data Awal

### **1. Tambah Data User (Mahasiswa & Dosen)**

```sql
-- Mahasiswa (training face recognition)
INSERT INTO users (user_id, full_name, nim, email, password_hash, role) VALUES
('STU001', 'fil', '2024001', 'fil@student.ac.id', '$2b$12$dummy', 'student'),
('STU002', 'John Doe', '2024002', 'john@student.ac.id', '$2b$12$dummy', 'student');

-- Dosen
INSERT INTO users (user_id, full_name, nim, email, password_hash, role) VALUES
('LEC001', 'Dr. Jane Smith', 'LEC001', 'jane@university.ac.id', '$2b$12$dummy', 'lecturer');
```

**PENTING:** `full_name` di database **HARUS SAMA PERSIS** dengan nama folder di `data/faces/`.
- Database: `full_name = 'fil'`
- Folder: `data/faces/fil/`

### **2. Tambah Data Course**

```sql
INSERT INTO courses (course_code, course_name, lecturer_id) VALUES
('CS101', 'Introduction to Computer Science', 'LEC001'),
('MATH201', 'Calculus II', 'LEC001');
```

### **3. Tambah Jadwal**

```sql
-- Format day: 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
INSERT INTO schedules (course_id, day, start_time, end_time, room) VALUES
(1, 'Monday', '08:00:00', '10:00:00', 'Room A101'),
(1, 'Wednesday', '08:00:00', '10:00:00', 'Room A101'),
(2, 'Tuesday', '10:00:00', '12:00:00', 'Room B202');
```

### **4. Tambah Enrollment (Mahasiswa daftar mata kuliah)**

```sql
INSERT INTO enrollments (user_id, course_id) VALUES
('STU001', 1),  -- fil enrolled in CS101
('STU001', 2),  -- fil enrolled in MATH201
('STU002', 1);  -- John enrolled in CS101
```

## 🎓 Training Face Recognition

### **1. Siapkan Foto Wajah**

```bash
# Struktur folder
data/faces/
├── fil/              # Nama HARUS sama dengan full_name di database
│   ├── 001.jpg
│   ├── 002.jpg
│   └── ...
├── John Doe/
│   ├── 001.jpg
│   └── ...
```

**Tips:**
- Minimal 15-20 foto per orang
- Variasi angle (depan, kiri, kanan, senyum, normal)
- Pencahayaan yang baik
- Resolusi minimal 640x480

### **2. Training Model**

```bash
source venv/bin/activate
python 08_retrain_model.py
```

Output:
```
✓ Processed 15 embeddings dari fil
✓ Processed 15 embeddings dari John Doe
✓ Total embeddings: 30
✓ Model tersimpan: data/face_encodings.pkl
```

## 🚀 Jalankan Sistem

### **1. Test Database Connection**

```bash
source venv/bin/activate
python academic_db_manager.py
```

Output expected:
```
✓ Database connection pool created
✓ Jadwal aktif ditemukan:
  Course: CS101 - Introduction to Computer Science
  Dosen: Dr. Jane Smith
  Waktu: 08:00:00 - 10:00:00
  Ruang: Room A101
```

### **2. Jalankan Sistem Presensi**

```bash
source venv/bin/activate
python 07_main_system.py
```

**Cara Kerja:**
- Sistem akan auto-detect jadwal yang sedang berlangsung berdasarkan hari & waktu
- Mahasiswa yang wajahnya dikenali akan otomatis tercatat hadir
- Status **present** jika dalam 15 menit pertama, **late** jika lewat 15 menit
- Data tersimpan di database table `attendances`

### **3. Cek Data Kehadiran**

```sql
-- Lihat kehadiran hari ini
SELECT 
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
ORDER BY a.recorded_at;
```

## 🔧 Troubleshooting

### **Error: User tidak ditemukan**
```
✗ User tidak ditemukan: fil
```
**Solusi:**
- Cek nama di database: `SELECT full_name FROM users WHERE full_name = 'fil';`
- Pastikan **case-sensitive match** dengan nama folder di `data/faces/`
- Update database jika perlu: `UPDATE users SET full_name = 'fil' WHERE nim = '2024001';`

### **Error: Tidak ada jadwal aktif**
```
✗ Tidak ada jadwal aktif saat ini
```
**Solusi:**
- Cek hari & waktu saat ini
- Pastikan ada jadwal yang match di database
- Query debug: 
```sql
SELECT * FROM schedules 
WHERE day = TO_CHAR(CURRENT_DATE, 'Day') 
  AND start_time <= CURRENT_TIME 
  AND end_time >= CURRENT_TIME;
```

### **Error: Enrollment tidak ditemukan**
```
✗ fil tidak terdaftar di CS101
```
**Solusi:**
- Tambahkan enrollment: 
```sql
INSERT INTO enrollments (user_id, course_id) 
SELECT user_id, 1 FROM users WHERE full_name = 'fil';
```

### **Error: Database connection failed**
**Solusi:**
- Cek `.env` file: `DATABASE_URL` valid?
- Test connection: `psql "postgresql://..."`
- Cek firewall/network jika menggunakan cloud database

## 📊 Monitoring & Reporting

### **Attendance Rate per Mahasiswa**
```sql
SELECT 
    u.full_name,
    u.nim,
    c.course_code,
    get_attendance_rate(u.user_id, c.course_id) as attendance_percentage
FROM users u
JOIN enrollments e ON u.user_id = e.user_id
JOIN courses c ON e.course_id = c.course_id
WHERE u.role = 'student'
ORDER BY c.course_code, u.full_name;
```

### **Summary Kehadiran Hari Ini**
```sql
SELECT * FROM v_attendance_summary 
WHERE student_name IN (
    SELECT DISTINCT u.full_name 
    FROM attendances a 
    JOIN enrollments e ON a.enrollment_id = e.enrollment_id 
    JOIN users u ON e.user_id = u.user_id
    WHERE a.attendance_date = CURRENT_DATE
);
```

## 🎯 Best Practices

1. **Training Model:**
   - Update model setiap ada mahasiswa baru
   - Retrain jika akurasi menurun
   - Gunakan foto dengan lighting yang baik

2. **Database:**
   - Backup database secara regular
   - Monitor disk usage untuk table `attendances`
   - Arsipkan data lama (>1 tahun) ke table terpisah

3. **Security:**
   - Jangan commit `.env` file ke git
   - Gunakan password yang strong untuk database
   - Enable SSL untuk connection jika production

4. **Performance:**
   - Raspberry Pi 5: expect 5-10 FPS
   - Batasi jumlah mahasiswa per jadwal (<100)
   - Gunakan index di table yang sering di-query

## 📞 Support

Jika ada masalah atau pertanyaan, cek:
- `FIX_LOG.txt` untuk history fix
- `PANDUAN_LENGKAP.md` untuk dokumentasi lengkap
- Database logs: `sudo journalctl -u postgresql`

---

**System ready!** 🚀 Selamat menggunakan sistem presensi otomatis untuk kampus Anda!
