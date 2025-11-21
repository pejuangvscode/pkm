"""
07 - Main System
Sistem utama presensi otomatis GKI Karawaci
Menggabungkan semua modul untuk sistem yang lengkap
"""

import cv2
import os
import time
from datetime import datetime
import config
from face_detector_yolo import YOLOFaceDetector
from face_recognizer_arcface import ArcFaceRecognizer
from attendance_manager import AttendanceManager
from unknown_face_collector import UnknownFaceCollector

class AttendanceSystem:
    """Sistem Presensi Otomatis"""
    
    def __init__(self):
        print("=== Inisialisasi Sistem Presensi GKI Karawaci ===")
        print("Menggunakan YOLO + ArcFace (Optimized for Raspberry Pi)\n")
        
        # Inisialisasi komponen
        print("Loading YOLO detector...")
        self.detector = YOLOFaceDetector()
        print("✓ YOLO Face model loaded")
        
        print("Loading ArcFace recognizer...")
        self.recognizer = ArcFaceRecognizer()
        self.attendance_manager = AttendanceManager()
        self.unknown_collector = UnknownFaceCollector()
        
        # Load model
        print("Loading trained model...")
        if not self.recognizer.load_model():
            print("⚠ Model belum dilatih. Wajah akan di-capture sebagai 'Unknown'")
            print("  Jalankan 08_retrain_model.py untuk melatih model\n")
            self.model_loaded = False
        else:
            num_people = len(set(self.recognizer.known_names))
            print(f"✓ Model loaded: {num_people} orang dikenal\n")
            self.model_loaded = True
        
        # State
        self.unknown_tracking = {}  # Track wajah unknown per frame
        self.notification_queue = []  # Queue untuk notifikasi
        self.recently_captured = []  # Blacklist wajah yang baru selesai di-capture (cooldown 60 detik)
        
        print("✓ Sistem siap!\n")
    
    def _draw_face_box(self, frame, face_location, name, confidence, status="recognized"):
        """Gambar kotak dan label di wajah"""
        top, right, bottom, left = face_location
        
        # Tentukan warna berdasarkan status
        if status == "recognized":
            color = config.BOX_COLOR_KNOWN
        elif status == "capturing":
            color = config.BOX_COLOR_CAPTURING
        else:  # unknown
            color = config.BOX_COLOR_UNKNOWN
        
        # Gambar kotak
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Label
        if status == "capturing":
            # Tampilkan progress capture
            label = f"Capturing: {name}"
        elif name == "Unknown":
            label = "Unknown"
        else:
            label = f"{name} ({confidence:.2f})"
        
        # Background untuk text
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, -1)
        cv2.putText(frame, label, (left + 6, bottom - 6),
                   cv2.FONT_HERSHEY_SIMPLEX, config.FONT_SCALE, 
                   config.TEXT_COLOR, config.FONT_THICKNESS)
    
    def _draw_notifications(self, frame):
        """Gambar notifikasi di layar"""
        y_offset = 70
        current_time = time.time()
        
        # Filter notifikasi yang masih aktif
        self.notification_queue = [
            notif for notif in self.notification_queue 
            if current_time - notif['time'] < config.DISPLAY_ATTENDANCE_DURATION
        ]
        
        # Tampilkan notifikasi
        for notif in self.notification_queue:
            text = notif['text']
            color = notif['color']
            
            # Background
            cv2.rectangle(frame, (10, y_offset - 25), (400, y_offset + 5), (0, 0, 0), -1)
            cv2.putText(frame, text, (15, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            y_offset += 35
    
    def _add_notification(self, text, color=(0, 255, 0)):
        """Tambah notifikasi"""
        self.notification_queue.append({
            'text': text,
            'color': color,
            'time': time.time()
        })
    
    def _process_recognized_face(self, name, confidence):
        """Proses wajah yang dikenali"""
        if self.attendance_manager.mark_attendance(name, confidence):
            self._add_notification(f"Hadir: {name}", (0, 255, 0))
    
    def _process_unknown_face(self, frame, face_location):
        """Proses wajah yang tidak dikenali"""
        top, right, bottom, left = face_location
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        
        # Cek apakah wajah ini baru saja di-capture (dalam cooldown)
        current_time = time.time()
        for captured_data in self.recently_captured[:]:  # Copy list untuk iterasi aman
            captured_x, captured_y, capture_time = captured_data
            # Hapus dari blacklist jika sudah lewat 60 detik
            if current_time - capture_time > 60:
                self.recently_captured.remove(captured_data)
                continue
            
            # Cek jarak dengan wajah yang baru di-capture
            distance = ((center_x - captured_x)**2 + (center_y - captured_y)**2)**0.5
            if distance < 80:  # Wajah yang sama dalam cooldown
                return "SKIP"  # Skip capture untuk wajah ini
        
        # Cari tracking terdekat (dalam radius 80 pixel)
        closest_key = None
        min_distance = 80  # threshold jarak
        
        for key, data in self.unknown_tracking.items():
            old_x, old_y = map(int, key.split('_'))
            distance = ((center_x - old_x)**2 + (center_y - old_y)**2)**0.5
            if distance < min_distance:
                min_distance = distance
                closest_key = key
        
        # Gunakan tracking yang ada atau buat baru
        if closest_key:
            location_key = closest_key
            tracking_data = self.unknown_tracking[location_key]
            person_id = tracking_data['person_id']
            tracking_data['last_seen'] = time.time()
        else:
            # Mulai capture baru
            location_key = f"{center_x}_{center_y}"
            person_id = self.unknown_collector.start_capture()
            self.unknown_tracking[location_key] = {
                'person_id': person_id,
                'last_seen': time.time()
            }
        
        # Tambah frame
        self.unknown_collector.add_frame(person_id, frame, face_location)
        
        # Cek jika capture selesai
        if self.unknown_collector.is_capture_complete(person_id):
            save_path = self.unknown_collector.save_captured_faces(person_id)
            if save_path:
                self._add_notification("Capture selesai! Silakan latih ulang model", (0, 255, 255))
                print(f"\n✓ Wajah baru tersimpan: {save_path}")
                print("  Jalankan 08_retrain_model.py untuk melatih ulang model\n")
                
                # Tambahkan ke blacklist dengan cooldown 60 detik
                self.recently_captured.append((center_x, center_y, current_time))
            
            # Hapus dari tracking
            del self.unknown_tracking[location_key]
            return None
        
        # Return progress untuk ditampilkan
        current, total, percentage = self.unknown_collector.get_capture_progress(person_id)
        return f"{current}/{total}"
    
    def _cleanup_old_tracking(self):
        """Bersihkan tracking yang sudah lama tidak terlihat"""
        current_time = time.time()
        timeout = 3  # 3 detik
        
        to_remove = []
        for location_key, data in self.unknown_tracking.items():
            if current_time - data['last_seen'] > timeout:
                # Cancel capture
                self.unknown_collector.cancel_capture(data['person_id'])
                to_remove.append(location_key)
        
        for key in to_remove:
            del self.unknown_tracking[key]
    
    def run(self):
        """Jalankan sistem"""
        print("Sistem berjalan...")
        print("Tekan 'q' untuk keluar")
        print("Tekan 's' untuk melihat statistik hari ini\n")
        
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        
        frame_count = 0
        fps_time = time.time()
        fps = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Gagal membaca dari kamera")
                break
            
            # Hitung FPS
            frame_count += 1
            if frame_count % 10 == 0:
                current_time = time.time()
                fps = 10 / (current_time - fps_time)
                fps_time = current_time
            
            # Deteksi wajah
            face_locations = self.detector.detect_faces(frame)
            
            if len(face_locations) > 0 and self.model_loaded:
                # Proses setiap wajah
                for face_location in face_locations:
                    # Recognize wajah (kirim full frame + bbox, biarkan recognizer yang crop)
                    name, confidence = self.recognizer.recognize_face(frame, bbox=face_location)
                    
                    if name != "Unknown":
                        # Wajah dikenali
                        self._draw_face_box(frame, face_location, name, confidence, "recognized")
                        self._process_recognized_face(name, confidence)
                    else:
                        # Wajah tidak dikenali - mulai capture
                        progress = self._process_unknown_face(frame, face_location)
                        if progress == "SKIP":
                            # Wajah dalam cooldown, skip
                            self._draw_face_box(frame, face_location, "Already Captured", 0, "unknown")
                        elif progress:
                            self._draw_face_box(frame, face_location, progress, 0, "capturing")
                        else:
                            self._draw_face_box(frame, face_location, "Unknown", 0, "unknown")
            
            elif len(face_locations) > 0 and not self.model_loaded:
                # Model belum di-load, tapi ada wajah - langsung capture
                for face_location in face_locations:
                    progress = self._process_unknown_face(frame, face_location)
                    if progress == "SKIP":
                        # Wajah dalam cooldown, skip
                        self._draw_face_box(frame, face_location, "Already Captured", 0, "unknown")
                    elif progress:
                        self._draw_face_box(frame, face_location, progress, 0, "capturing")
                    else:
                        self._draw_face_box(frame, face_location, "Unknown", 0, "unknown")
            
            # Cleanup tracking lama
            self._cleanup_old_tracking()
            
            # Tampilkan info sistem
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            if self.model_loaded:
                cv2.putText(frame, f"Known: {self.recognizer.get_person_count()}", (10, 55),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Tampilkan notifikasi
            self._draw_notifications(frame)
            
            # Tampilkan frame
            cv2.imshow('GKI Karawaci - Attendance System', frame)
            
            # Handle keyboard
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                self._show_statistics()
        
        cap.release()
        cv2.destroyAllWindows()
        print("\n✓ Sistem berhenti")
    
    def _show_statistics(self):
        """Tampilkan statistik presensi hari ini"""
        print("\n" + "="*50)
        print("STATISTIK PRESENSI HARI INI")
        print("="*50)
        
        stats = self.attendance_manager.get_attendance_stats()
        print(f"Tanggal: {stats['date']}")
        print(f"Total kehadiran: {stats['unique_attendees']} orang")
        print(f"Total records: {stats['total_records']}")
        
        if stats['names']:
            print("\nDaftar Hadir:")
            for idx, name in enumerate(stats['names'], 1):
                print(f"  {idx}. {name}")
        
        print("="*50 + "\n")

# Main program
if __name__ == "__main__":
    try:
        system = AttendanceSystem()
        system.run()
    except KeyboardInterrupt:
        print("\n\n✓ Program dihentikan oleh user")
    except Exception as e:
        print(f"\n⚠ Error: {e}")
        import traceback
        traceback.print_exc()
