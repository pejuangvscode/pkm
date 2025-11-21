"""
05 - Attendance Manager
Modul untuk mengelola data presensi
"""

import csv
import os
from datetime import datetime, timedelta
import config

class AttendanceManager:
    """Class untuk mengelola presensi"""
    
    def __init__(self):
        self.attendance_file = config.ATTENDANCE_FILE
        self.cooldown = config.ATTENDANCE_COOLDOWN
        self.last_attendance = {}  # {name: timestamp}
        self._initialize_file()
    
    def _initialize_file(self):
        """Inisialisasi file CSV jika belum ada"""
        if not os.path.exists(self.attendance_file):
            with open(self.attendance_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Nama', 'Tanggal', 'Waktu', 'Confidence'])
    
    def mark_attendance(self, name, confidence):
        """
        Tandai kehadiran seseorang
        
        Args:
            name: Nama orang
            confidence: Confidence score (0-1)
            
        Returns:
            True jika berhasil ditandai, False jika masih dalam cooldown
        """
        now = datetime.now()
        
        # Cek cooldown
        if name in self.last_attendance:
            time_diff = (now - self.last_attendance[name]).total_seconds()
            if time_diff < self.cooldown:
                remaining = int(self.cooldown - time_diff)
                print(f"⏳ {name} sudah absen. Cooldown: {remaining}s")
                return False
        
        # Catat presensi
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        with open(self.attendance_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, date_str, time_str, f"{confidence:.3f}"])
        
        self.last_attendance[name] = now
        print(f"✓ Presensi tercatat: {name} pada {time_str}")
        return True
    
    def get_today_attendance(self):
        """Mendapatkan daftar yang sudah hadir hari ini"""
        today = datetime.now().strftime("%Y-%m-%d")
        attendees = []
        
        if not os.path.exists(self.attendance_file):
            return attendees
        
        with open(self.attendance_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['Tanggal'] == today:
                    attendees.append({
                        'nama': row['Nama'],
                        'waktu': row['Waktu'],
                        'confidence': float(row['Confidence'])
                    })
        
        return attendees
    
    def get_attendance_stats(self, date=None):
        """
        Mendapatkan statistik presensi
        
        Args:
            date: Tanggal dalam format YYYY-MM-DD. None untuk hari ini.
            
        Returns:
            Dictionary dengan statistik
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        attendees = []
        
        if os.path.exists(self.attendance_file):
            with open(self.attendance_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['Tanggal'] == date:
                        attendees.append(row['Nama'])
        
        unique_attendees = list(set(attendees))
        
        return {
            'date': date,
            'total_records': len(attendees),
            'unique_attendees': len(unique_attendees),
            'names': unique_attendees
        }

# Testing
if __name__ == "__main__":
    print("=== Test Attendance Manager ===\n")
    
    manager = AttendanceManager()
    
    # Test mark attendance
    print("Test 1: Mark attendance")
    manager.mark_attendance("John Doe", 0.95)
    manager.mark_attendance("Jane Smith", 0.87)
    
    print("\nTest 2: Mark same person (should be in cooldown)")
    manager.mark_attendance("John Doe", 0.93)
    
    print("\nTest 3: Get today's attendance")
    today = manager.get_today_attendance()
    for record in today:
        print(f"  {record['nama']} - {record['waktu']} (confidence: {record['confidence']:.2f})")
    
    print("\nTest 4: Get statistics")
    stats = manager.get_attendance_stats()
    print(f"  Tanggal: {stats['date']}")
    print(f"  Total records: {stats['total_records']}")
    print(f"  Unique attendees: {stats['unique_attendees']}")
    print(f"  Names: {', '.join(stats['names'])}")
    
    print("\n✓ Test selesai")
