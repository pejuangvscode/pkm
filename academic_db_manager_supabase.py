"""
Academic Database Manager for Attendance System (Supabase Client Version)
Mengelola koneksi dan operasi database menggunakan Supabase Python Client
"""

from supabase import create_client, Client
from datetime import datetime, date, time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AcademicDBManager:
    def __init__(self):
        """Initialize Supabase client connection"""
        self.supabase: Client = None
        self._current_schedule_cache = None
        self._cache_timestamp = None
        self._create_client()
    
    def _create_client(self):
        """Create Supabase client"""
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if not supabase_url or not supabase_key:
                print("⚠️ SUPABASE_URL atau SUPABASE_KEY tidak ditemukan di .env")
                print("   Cara setup:")
                print("   1. Buka Supabase Dashboard → Settings → API")
                print("   2. Copy Project URL → SUPABASE_URL")
                print("   3. Copy anon/public key → SUPABASE_KEY")
                return
            
            if supabase_url == "your_supabase_url_here" or supabase_key == "your_anon_key_here":
                print("⚠️ SUPABASE_URL atau SUPABASE_KEY masih placeholder!")
                print("   Update nilai di file .env dengan nilai asli dari Supabase Dashboard")
                return
            
            self.supabase = create_client(supabase_url, supabase_key)
            print("✓ Supabase client connected")
            
        except Exception as e:
            print(f"✗ Error creating Supabase client: {e}")
            self.supabase = None
    
    def is_connected(self):
        """Check if connected to Supabase"""
        return self.supabase is not None
    
    def get_current_schedule(self):
        """
        Get current active schedule based on current day and time
        Returns: schedule dict or None
        """
        if not self.is_connected():
            return None
        
        # Cache for 5 minutes to avoid excessive queries
        now = datetime.now()
        if (self._current_schedule_cache and 
            self._cache_timestamp and 
            (now - self._cache_timestamp).seconds < 300):
            return self._current_schedule_cache
        
        try:
            current_day = now.strftime('%A')  # Monday, Tuesday, etc.
            current_time = now.time()
            
            # Query schedules for current day
            response = self.supabase.table('schedules')\
                .select('*')\
                .eq('day', current_day)\
                .execute()
            
            if not response.data:
                return None
            
            # Filter by time (check if current time is within schedule)
            for schedule in response.data:
                start_time = datetime.strptime(schedule['start_time'], '%H:%M:%S').time()
                end_time = datetime.strptime(schedule['end_time'], '%H:%M:%S').time()
                
                if start_time <= current_time <= end_time:
                    # Cache result
                    self._current_schedule_cache = schedule
                    self._cache_timestamp = now
                    return schedule
            
            return None
            
        except Exception as e:
            print(f"✗ Error getting current schedule: {e}")
            return None
    
    def get_user_by_name(self, full_name: str):
        """
        Find user by full name (case-insensitive)
        Args:
            full_name: Full name to search
        Returns: user dict or None
        """
        if not self.is_connected():
            return None
        
        try:
            response = self.supabase.table('users')\
                .select('*')\
                .ilike('full_name', full_name)\
                .limit(1)\
                .execute()
            
            if response.data:
                return response.data[0]
            return None
            
        except Exception as e:
            print(f"✗ Error finding user '{full_name}': {e}")
            return None
    
    def get_enrollment_id(self, user_id: str, course_id: int):
        """
        Get enrollment ID for a user in a course
        Args:
            user_id: User ID
            course_id: Course ID
        Returns: enrollment_id or None
        """
        if not self.is_connected():
            return None
        
        try:
            response = self.supabase.table('enrollments')\
                .select('enrollment_id')\
                .eq('user_id', user_id)\
                .eq('course_id', course_id)\
                .limit(1)\
                .execute()
            
            if response.data:
                return response.data[0]['enrollment_id']
            return None
            
        except Exception as e:
            print(f"✗ Error getting enrollment: {e}")
            return None
    
    def check_today_attendance(self, enrollment_id: int, schedule_id: int):
        """
        Check if attendance already recorded today
        Args:
            enrollment_id: Enrollment ID
            schedule_id: Schedule ID
        Returns: attendance record or None
        """
        if not self.is_connected():
            return None
        
        try:
            today = date.today()
            
            response = self.supabase.table('attendances')\
                .select('*')\
                .eq('enrollment_id', enrollment_id)\
                .eq('schedule_id', schedule_id)\
                .eq('attendance_date', today.isoformat())\
                .limit(1)\
                .execute()
            
            if response.data:
                return response.data[0]
            return None
            
        except Exception as e:
            print(f"✗ Error checking attendance: {e}")
            return None
    
    def save_attendance(self, full_name: str):
        """
        Save attendance for a recognized person
        
        Workflow:
        1. Get current schedule (by day & time)
        2. Find user by full_name
        3. Check if user enrolled in the course
        4. Determine status (present/late based on time)
        5. Save or update attendance record
        
        Args:
            full_name: Full name of the person
        
        Returns:
            dict with status info or None if failed
        """
        if not self.is_connected():
            print("✗ Database not connected")
            return None
        
        try:
            # Step 1: Get current schedule
            schedule = self.get_current_schedule()
            if not schedule:
                print(f"⚠️ No active schedule for {full_name}")
                return {
                    'success': False,
                    'reason': 'no_active_schedule',
                    'message': 'Tidak ada jadwal aktif saat ini'
                }
            
            # Step 2: Find user
            user = self.get_user_by_name(full_name)
            if not user:
                print(f"⚠️ User '{full_name}' not found in database")
                return {
                    'success': False,
                    'reason': 'user_not_found',
                    'message': f'User {full_name} tidak terdaftar'
                }
            
            # Step 3: Check enrollment
            enrollment_id = self.get_enrollment_id(
                user['user_id'], 
                schedule['course_id']
            )
            
            if not enrollment_id:
                print(f"⚠️ {full_name} not enrolled in this course")
                return {
                    'success': False,
                    'reason': 'not_enrolled',
                    'message': f'{full_name} tidak terdaftar di mata kuliah ini'
                }
            
            # Step 4: Determine status (present vs late)
            current_time = datetime.now().time()
            start_time = datetime.strptime(schedule['start_time'], '%H:%M:%S').time()
            
            # Calculate time difference in minutes
            current_datetime = datetime.combine(date.today(), current_time)
            start_datetime = datetime.combine(date.today(), start_time)
            time_diff = (current_datetime - start_datetime).total_seconds() / 60
            
            # Late if more than 15 minutes after start time
            status = 'late' if time_diff > 15 else 'present'
            
            # Step 5: Check if already recorded today
            existing = self.check_today_attendance(
                enrollment_id, 
                schedule['schedule_id']
            )
            
            today = date.today()
            now = datetime.now()
            
            if existing:
                # Update existing record (in case status changed)
                response = self.supabase.table('attendances')\
                    .update({
                        'status': status,
                        'recorded_at': now.isoformat()
                    })\
                    .eq('attendance_id', existing['attendance_id'])\
                    .execute()
                
                print(f"✓ Updated attendance for {full_name} - Status: {status}")
                return {
                    'success': True,
                    'action': 'updated',
                    'status': status,
                    'user': user,
                    'schedule': schedule,
                    'time_diff_minutes': time_diff
                }
            else:
                # Insert new record
                response = self.supabase.table('attendances')\
                    .insert({
                        'enrollment_id': enrollment_id,
                        'schedule_id': schedule['schedule_id'],
                        'attendance_date': today.isoformat(),
                        'status': status,
                        'recorded_at': now.isoformat()
                    })\
                    .execute()
                
                print(f"✓ Saved attendance for {full_name} - Status: {status}")
                return {
                    'success': True,
                    'action': 'created',
                    'status': status,
                    'user': user,
                    'schedule': schedule,
                    'time_diff_minutes': time_diff
                }
                
        except Exception as e:
            print(f"✗ Error saving attendance for {full_name}: {e}")
            return {
                'success': False,
                'reason': 'database_error',
                'message': str(e)
            }
    
    def get_today_attendances(self):
        """Get all attendances for today"""
        if not self.is_connected():
            return []
        
        try:
            today = date.today()
            
            response = self.supabase.table('attendances')\
                .select('*, enrollments(*, users(*), courses(*)), schedules(*)')\
                .eq('attendance_date', today.isoformat())\
                .order('recorded_at', desc=True)\
                .execute()
            
            return response.data if response.data else []
            
        except Exception as e:
            print(f"✗ Error getting today's attendances: {e}")
            return []
    
    def get_schedule_attendances(self, schedule_id: int, attendance_date: date = None):
        """Get attendances for a specific schedule"""
        if not self.is_connected():
            return []
        
        try:
            if not attendance_date:
                attendance_date = date.today()
            
            response = self.supabase.table('attendances')\
                .select('*, enrollments(*, users(*)), schedules(*)')\
                .eq('schedule_id', schedule_id)\
                .eq('attendance_date', attendance_date.isoformat())\
                .order('recorded_at', desc=True)\
                .execute()
            
            return response.data if response.data else []
            
        except Exception as e:
            print(f"✗ Error getting schedule attendances: {e}")
            return []
    
    def __del__(self):
        """Cleanup on deletion"""
        # Supabase client handles cleanup automatically
        pass


if __name__ == "__main__":
    """Test the database manager"""
    print("Testing AcademicDBManager with Supabase Client...")
    print("="*70)
    
    db = AcademicDBManager()
    
    if not db.is_connected():
        print("\n✗ Failed to connect to Supabase!")
        print("Check your .env file for SUPABASE_URL and SUPABASE_KEY")
        exit(1)
    
    print("\n✓ Connected to Supabase!")
    
    # Test 1: Get current schedule
    print("\n" + "="*70)
    print("TEST 1: Current Schedule")
    print("="*70)
    schedule = db.get_current_schedule()
    if schedule:
        print(f"✓ Active schedule found:")
        print(f"  Course ID: {schedule.get('course_id')}")
        print(f"  Day: {schedule.get('day')}")
        print(f"  Time: {schedule.get('start_time')} - {schedule.get('end_time')}")
        print(f"  Room: {schedule.get('room')}")
    else:
        print("- No active schedule at this time")
    
    # Test 2: Find user
    print("\n" + "="*70)
    print("TEST 2: Find User")
    print("="*70)
    user = db.get_user_by_name("Prabowo Subianto")
    if user:
        print(f"✓ User found:")
        print(f"  ID: {user.get('user_id')}")
        print(f"  Name: {user.get('full_name')}")
        print(f"  NIM: {user.get('nim')}")
        print(f"  Role: {user.get('role')}")
    else:
        print("- User 'Prabowo Subianto' not found")
    
    # Test 3: Save attendance (if schedule active and user found)
    if schedule and user:
        print("\n" + "="*70)
        print("TEST 3: Save Attendance")
        print("="*70)
        result = db.save_attendance("Prabowo Subianto")
        if result and result.get('success'):
            print(f"✓ Attendance saved:")
            print(f"  Action: {result.get('action')}")
            print(f"  Status: {result.get('status')}")
            print(f"  Time diff: {result.get('time_diff_minutes'):.1f} minutes")
        else:
            print(f"✗ Failed to save attendance:")
            print(f"  Reason: {result.get('reason') if result else 'Unknown'}")
            print(f"  Message: {result.get('message') if result else 'Unknown'}")
    
    print("\n" + "="*70)
    print("✓ Tests complete!")
    print("="*70)
