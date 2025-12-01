"""
Academic Database Manager for Attendance System
Mengelola koneksi dan operasi database untuk sistem presensi akademik
"""

import psycopg2
from psycopg2 import pool
from datetime import datetime, date, time
import os
from dotenv import load_dotenv
import uuid

# Load environment variables
load_dotenv()

class AcademicDBManager:
    def __init__(self):
        """Initialize database connection pool"""
        self.connection_pool = None
        self._create_connection_pool()
        self._current_schedule_cache = None
    
    def _create_connection_pool(self):
        """Create PostgreSQL connection pool"""
        try:
            db_url = os.getenv('DATABASE_URL')
            if not db_url:
                print("⚠️ DATABASE_URL tidak ditemukan di .env")
                return
            
            # Parse connection string
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 5,  # Min & max connections
                db_url
            )
            print("✓ Database connection pool created")
            
        except Exception as e:
            print(f"✗ Error creating connection pool: {e}")
            self.connection_pool = None
    
    def get_connection(self):
        """Get connection from pool"""
        if not self.connection_pool:
            return None
        try:
            return self.connection_pool.getconn()
        except Exception as e:
            print(f"✗ Error getting connection: {e}")
            return None
    
    def return_connection(self, conn):
        """Return connection to pool"""
        if self.connection_pool and conn:
            self.connection_pool.putconn(conn)
    
    def close_all_connections(self):
        """Close all connections in pool"""
        if self.connection_pool:
            self.connection_pool.closeall()
            print("✓ All database connections closed")
    
    def get_user_by_name(self, full_name: str):
        """
        Cari user berdasarkan full_name (case-insensitive)
        
        Args:
            full_name: Nama lengkap user
            
        Returns:
            Dict user data atau None
        """
        conn = self.get_connection()
        if not conn:
            return None
        
        try:
            cur = conn.cursor()
            
            cur.execute("""
                SELECT user_id, full_name, nim, email, role 
                FROM users 
                WHERE LOWER(full_name) = LOWER(%s) 
                LIMIT 1
            """, (full_name,))
            
            result = cur.fetchone()
            cur.close()
            
            if result:
                user_data = {
                    'user_id': result[0],
                    'full_name': result[1],
                    'nim': result[2],
                    'email': result[3],
                    'role': result[4]
                }
                print(f"  ✓ User ditemukan: {full_name} (NIM: {user_data['nim']})")
                return user_data
            else:
                print(f"  ✗ User tidak ditemukan: {full_name}")
                return None
                
        except Exception as e:
            print(f"  ✗ Error get_user_by_name: {e}")
            return None
        finally:
            self.return_connection(conn)
    
    def get_current_schedule(self):
        """
        Dapatkan jadwal yang sedang berlangsung berdasarkan hari dan waktu sekarang
        
        Returns:
            Dict schedule data atau None
        """
        # Cek cache (valid untuk 5 menit)
        if self._current_schedule_cache:
            cache_time, schedule_data = self._current_schedule_cache
            if (datetime.now() - cache_time).seconds < 300:  # 5 menit
                return schedule_data
        
        conn = self.get_connection()
        if not conn:
            return None
        
        try:
            cur = conn.cursor()
            
            # Get current day and time
            now = datetime.now()
            current_day = now.strftime('%A')  # Monday, Tuesday, etc.
            current_time = now.time()
            
            cur.execute("""
                SELECT s.schedule_id, s.course_id, s.day, s.start_time, s.end_time, s.room,
                       c.course_code, c.course_name, c.lecturer_id,
                       u.full_name as lecturer_name
                FROM schedules s
                JOIN courses c ON s.course_id = c.course_id
                JOIN users u ON c.lecturer_id = u.user_id
                WHERE s.day = %s 
                  AND s.start_time <= %s 
                  AND s.end_time >= %s
                LIMIT 1
            """, (current_day, current_time, current_time))
            
            result = cur.fetchone()
            cur.close()
            
            if result:
                schedule_data = {
                    'schedule_id': result[0],
                    'course_id': result[1],
                    'day': result[2],
                    'start_time': result[3],
                    'end_time': result[4],
                    'room': result[5],
                    'course_code': result[6],
                    'course_name': result[7],
                    'lecturer_id': result[8],
                    'lecturer_name': result[9]
                }
                
                # Cache the result
                self._current_schedule_cache = (now, schedule_data)
                
                print(f"  ✓ Schedule aktif: {schedule_data['course_code']} - {schedule_data['course_name']}")
                print(f"    Ruang: {schedule_data['room']} | {schedule_data['start_time']} - {schedule_data['end_time']}")
                return schedule_data
            else:
                print(f"  ✗ Tidak ada jadwal aktif untuk {current_day} jam {current_time}")
                self._current_schedule_cache = None
                return None
                
        except Exception as e:
            print(f"  ✗ Error get_current_schedule: {e}")
            return None
        finally:
            self.return_connection(conn)
    
    def get_enrollment_id(self, user_id: str, course_id: int):
        """
        Dapatkan enrollment_id untuk user dan course tertentu
        
        Args:
            user_id: ID user
            course_id: ID course
            
        Returns:
            enrollment_id atau None
        """
        conn = self.get_connection()
        if not conn:
            return None
        
        try:
            cur = conn.cursor()
            
            cur.execute("""
                SELECT enrollment_id 
                FROM enrollments 
                WHERE user_id = %s AND course_id = %s
            """, (user_id, course_id))
            
            result = cur.fetchone()
            cur.close()
            
            if result:
                return result[0]
            else:
                print(f"  ✗ Enrollment tidak ditemukan untuk user {user_id} di course {course_id}")
                return None
                
        except Exception as e:
            print(f"  ✗ Error get_enrollment_id: {e}")
            return None
        finally:
            self.return_connection(conn)
    
    def save_attendance(self, full_name: str):
        """
        Simpan kehadiran untuk user pada jadwal yang sedang aktif
        
        Workflow:
        1. Cari user berdasarkan nama
        2. Dapatkan jadwal yang sedang aktif
        3. Cek enrollment user di course tersebut
        4. Simpan/update attendance
        
        Args:
            full_name: Nama lengkap user (dari face recognition)
            
        Returns:
            True jika berhasil, False jika gagal
        """
        # 1. Cari user
        user = self.get_user_by_name(full_name)
        if not user:
            print(f"  ✗ User tidak ditemukan: {full_name}")
            return False
        
        # 2. Dapatkan jadwal aktif
        schedule = self.get_current_schedule()
        if not schedule:
            print(f"  ✗ Tidak ada jadwal aktif saat ini")
            return False
        
        # 3. Cek enrollment
        enrollment_id = self.get_enrollment_id(user['user_id'], schedule['course_id'])
        if not enrollment_id:
            print(f"  ✗ {full_name} tidak terdaftar di {schedule['course_code']}")
            return False
        
        # 4. Simpan attendance
        conn = self.get_connection()
        if not conn:
            return False
        
        try:
            cur = conn.cursor()
            
            today = date.today()
            now = datetime.now()
            current_time = now.time()
            
            # Tentukan status (present/late)
            # Late jika lebih dari 15 menit setelah jadwal mulai
            start_time_minutes = schedule['start_time'].hour * 60 + schedule['start_time'].minute
            current_time_minutes = current_time.hour * 60 + current_time.minute
            
            if current_time_minutes - start_time_minutes > 15:
                status = 'late'
            else:
                status = 'present'
            
            # Cek apakah sudah ada attendance hari ini
            cur.execute("""
                SELECT attendance_id, status 
                FROM attendances 
                WHERE enrollment_id = %s 
                  AND schedule_id = %s 
                  AND attendance_date = %s
            """, (enrollment_id, schedule['schedule_id'], today))
            
            result = cur.fetchone()
            
            if result:
                # Update existing attendance
                attendance_id, old_status = result
                
                # Hanya update jika status lebih baik (late -> present)
                if old_status == 'absent' or (old_status == 'late' and status == 'present'):
                    cur.execute("""
                        UPDATE attendances
                        SET status = %s, recorded_at = %s
                        WHERE attendance_id = %s
                    """, (status, now, attendance_id))
                    
                    print(f"  ✓ Attendance diupdate: {full_name} ({old_status} -> {status})")
                else:
                    print(f"  ℹ️ Attendance sudah tercatat: {full_name} ({old_status})")
            else:
                # Insert new attendance
                cur.execute("""
                    INSERT INTO attendances
                    (enrollment_id, schedule_id, attendance_date, status, recorded_at)
                    VALUES (%s, %s, %s, %s, %s)
                """, (enrollment_id, schedule['schedule_id'], today, status, now))
                
                print(f"  ✓ Attendance baru: {full_name} - {status.upper()} ({now.strftime('%H:%M:%S')})")
            
            conn.commit()
            cur.close()
            return True
            
        except Exception as e:
            print(f"  ✗ Error save_attendance: {e}")
            conn.rollback()
            return False
        finally:
            self.return_connection(conn)
    
    def get_attendance_summary(self, schedule_id: int = None):
        """
        Dapatkan ringkasan kehadiran untuk jadwal tertentu
        
        Args:
            schedule_id: ID schedule (jika None, gunakan jadwal aktif)
            
        Returns:
            List of attendance records
        """
        if not schedule_id:
            schedule = self.get_current_schedule()
            if not schedule:
                return []
            schedule_id = schedule['schedule_id']
        
        conn = self.get_connection()
        if not conn:
            return []
        
        try:
            cur = conn.cursor()
            
            today = date.today()
            
            cur.execute("""
                SELECT u.full_name, u.nim, a.status, a.recorded_at
                FROM attendances a
                JOIN enrollments e ON a.enrollment_id = e.enrollment_id
                JOIN users u ON e.user_id = u.user_id
                WHERE a.schedule_id = %s 
                  AND a.attendance_date = %s
                ORDER BY a.recorded_at
            """, (schedule_id, today))
            
            results = cur.fetchall()
            cur.close()
            
            attendance_list = []
            for row in results:
                attendance_list.append({
                    'full_name': row[0],
                    'nim': row[1],
                    'status': row[2],
                    'recorded_at': row[3]
                })
            
            return attendance_list
            
        except Exception as e:
            print(f"  ✗ Error get_attendance_summary: {e}")
            return []
        finally:
            self.return_connection(conn)


if __name__ == "__main__":
    # Test connection
    print("=== Test Academic DB Manager ===\n")
    
    manager = AcademicDBManager()
    
    # Test get current schedule
    schedule = manager.get_current_schedule()
    
    if schedule:
        print(f"\n✓ Jadwal aktif ditemukan:")
        print(f"  Course: {schedule['course_code']} - {schedule['course_name']}")
        print(f"  Dosen: {schedule['lecturer_name']}")
        print(f"  Waktu: {schedule['start_time']} - {schedule['end_time']}")
        print(f"  Ruang: {schedule['room']}")
    
    # Close connections
    manager.close_all_connections()
