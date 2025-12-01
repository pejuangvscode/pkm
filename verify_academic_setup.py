"""
Verify Academic Database Setup
Script untuk memverifikasi data dan koneksi database sebelum menjalankan sistem
"""

from academic_db_manager import AcademicDBManager
from datetime import datetime, time
import os

def verify_database():
    """Verifikasi koneksi dan data database"""
    print("=" * 60)
    print("VERIFIKASI DATABASE AKADEMIK")
    print("=" * 60)
    
    manager = AcademicDBManager()
    
    # 1. Test connection
    print("\n1. Testing Database Connection...")
    conn = manager.get_connection()
    if conn:
        print("   ✓ Database connected successfully")
        manager.return_connection(conn)
    else:
        print("   ✗ Database connection failed!")
        print("   → Cek file .env dan DATABASE_URL")
        return False
    
    # 2. Check users
    print("\n2. Checking Users Table...")
    conn = manager.get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT user_id, full_name, nim, role FROM users WHERE role = 'student' LIMIT 10")
        users = cur.fetchall()
        cur.close()
        
        if users:
            print(f"   ✓ Found {len(users)} student(s)")
            for user in users:
                print(f"     - {user[1]} (NIM: {user[2]}, ID: {user[0]})")
        else:
            print("   ✗ No students found in database")
            print("   → Tambahkan data mahasiswa dulu")
            
    except Exception as e:
        print(f"   ✗ Error querying users: {e}")
    finally:
        manager.return_connection(conn)
    
    # 3. Check current schedule
    print("\n3. Checking Current Schedule...")
    now = datetime.now()
    current_day = now.strftime('%A')
    current_time = now.time()
    
    print(f"   Current time: {current_day}, {current_time.strftime('%H:%M:%S')}")
    
    schedule = manager.get_current_schedule()
    if schedule:
        print(f"   ✓ Active schedule found!")
        print(f"     Course: {schedule['course_code']} - {schedule['course_name']}")
        print(f"     Time: {schedule['start_time']} - {schedule['end_time']}")
        print(f"     Room: {schedule['room']}")
        print(f"     Lecturer: {schedule['lecturer_name']}")
    else:
        print(f"   ℹ️ No active schedule at this time")
        print(f"   → Sistem hanya bisa simpan attendance jika ada jadwal aktif")
    
    # 4. Check enrollments for active schedule
    if schedule:
        print("\n4. Checking Enrollments for Active Schedule...")
        conn = manager.get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT u.user_id, u.full_name, u.nim, e.enrollment_id
                FROM enrollments e
                JOIN users u ON e.user_id = u.user_id
                WHERE e.course_id = %s
                ORDER BY u.full_name
            """, (schedule['course_id'],))
            
            enrollments = cur.fetchall()
            cur.close()
            
            if enrollments:
                print(f"   ✓ Found {len(enrollments)} enrolled student(s)")
                for enr in enrollments:
                    print(f"     - {enr[1]} (NIM: {enr[2]}, Enrollment ID: {enr[3]})")
            else:
                print(f"   ✗ No students enrolled in this course")
                
        except Exception as e:
            print(f"   ✗ Error querying enrollments: {e}")
        finally:
            manager.return_connection(conn)
    
    # 5. Check today's attendance
    print("\n5. Checking Today's Attendance...")
    if schedule:
        attendance_list = manager.get_attendance_summary(schedule['schedule_id'])
        if attendance_list:
            print(f"   ✓ Found {len(attendance_list)} attendance record(s) today")
            for att in attendance_list:
                print(f"     - {att['full_name']} ({att['nim']}): {att['status'].upper()} at {att['recorded_at'].strftime('%H:%M:%S')}")
        else:
            print(f"   ℹ️ No attendance records yet today")
    else:
        print(f"   ⊗ Skipped (no active schedule)")
    
    # 6. Check face recognition model
    print("\n6. Checking Face Recognition Model...")
    if os.path.exists('data/face_encodings.pkl'):
        import pickle
        data = pickle.load(open('data/face_encodings.pkl', 'rb'))
        known_names = data.get('names', [])
        known_embeddings = data.get('embeddings', [])
        
        print(f"   ✓ Model loaded: {len(known_embeddings)} embeddings")
        print(f"   ✓ Known people: {len(set(known_names))} orang")
        
        # List known names
        unique_names = sorted(set(known_names))
        for name in unique_names:
            count = known_names.count(name)
            print(f"     - {name}: {count} embeddings")
            
        # Check if names match database
        print("\n   Verifying names match database...")
        conn = manager.get_connection()
        try:
            cur = conn.cursor()
            mismatches = []
            
            for name in unique_names:
                cur.execute("SELECT user_id FROM users WHERE LOWER(full_name) = LOWER(%s)", (name,))
                result = cur.fetchone()
                if not result:
                    mismatches.append(name)
                    print(f"     ✗ '{name}' tidak ada di database users")
                else:
                    print(f"     ✓ '{name}' match dengan database")
            
            cur.close()
            
            if mismatches:
                print(f"\n   ⚠️ WARNING: {len(mismatches)} nama tidak match dengan database!")
                print(f"   → Update nama folder atau tambahkan user di database")
            
        except Exception as e:
            print(f"   ✗ Error checking names: {e}")
        finally:
            manager.return_connection(conn)
            
    else:
        print(f"   ✗ Model not found: data/face_encodings.pkl")
        print(f"   → Jalankan 08_retrain_model.py untuk training model")
    
    # 7. Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if conn and schedule:
        print("✓ Database: Connected")
        print(f"✓ Active Schedule: {schedule['course_code']} - {schedule['course_name']}")
        print(f"✓ Time: {schedule['start_time']} - {schedule['end_time']}")
        
        if os.path.exists('data/face_encodings.pkl'):
            print("✓ Face Recognition Model: Loaded")
            print("\n🚀 SISTEM SIAP DIJALANKAN!")
            print("   Jalankan: python 07_main_system.py")
        else:
            print("✗ Face Recognition Model: Not Found")
            print("\n⚠️ PERLU TRAINING MODEL DULU!")
            print("   1. Siapkan foto di: data/faces/[nama_lengkap]/")
            print("   2. Jalankan: python 08_retrain_model.py")
    elif conn and not schedule:
        print("✓ Database: Connected")
        print("✗ Active Schedule: None")
        print("\nℹ️ Tidak ada jadwal aktif saat ini")
        print("   Sistem akan skip save attendance jika tidak ada jadwal")
    else:
        print("✗ Database: Connection Failed")
        print("\n⚠️ SETUP DATABASE DULU!")
        print("   1. Edit file .env dengan DATABASE_URL yang benar")
        print("   2. Jalankan SQL schema di database")
    
    print("=" * 60)
    
    manager.close_all_connections()
    return True


if __name__ == "__main__":
    verify_database()
