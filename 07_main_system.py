"""
07 - Main System
Sistem utama presensi otomatis untuk kampus/akademik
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

class AttendanceSystem:
    """Sistem Presensi Otomatis"""
    
    def __init__(self):
        print("=== Inisialisasi Sistem Presensi Akademik ===")
        print("Menggunakan YOLO + ArcFace (Optimized for Raspberry Pi)\n")
        
        # Inisialisasi komponen
        print("Loading YOLO detector...")
        self.detector = YOLOFaceDetector()
        print("✓ YOLO Face model loaded")
        
        print("Loading ArcFace recognizer...")
        self.recognizer = ArcFaceRecognizer()
        self.attendance_manager = AttendanceManager()
        
        # Load model
        print("Loading trained model...")
        if not self.recognizer.load_model():
            print("⚠ Model belum dilatih. Sistem tidak dapat berjalan.")
            print("  Jalankan 08_retrain_model.py untuk melatih model\n")
            self.model_loaded = False
        else:
            num_people = len(set(self.recognizer.known_names))
            print(f"✓ Model loaded: {num_people} orang dikenal\n")
            self.model_loaded = True
        
        print("✓ Sistem siap!\n")
    
    def _draw_face_box(self, frame, face_location, name, confidence, status="recognized"):
        """Gambar kotak dan label di wajah"""
        top, right, bottom, left = face_location
        
        # Tentukan warna berdasarkan status
        if status == "recognized":
            color = config.BOX_COLOR_KNOWN
        else:  # unknown
            color = config.BOX_COLOR_UNKNOWN
        
        # Gambar kotak
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Label
        if name == "Unknown":
            label = "Unknown"
        else:
            label = f"{name} ({confidence:.2f})"
        
        # Background untuk text
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, -1)
        cv2.putText(frame, label, (left + 6, bottom - 6),
                   cv2.FONT_HERSHEY_SIMPLEX, config.FONT_SCALE, 
                   config.TEXT_COLOR, config.FONT_THICKNESS)
    
    def _process_recognized_face(self, name, confidence):
        """Proses wajah yang dikenali"""
        # Mark attendance tanpa notifikasi
        self.attendance_manager.mark_attendance(name, confidence)
    
    def run(self):
        """Jalankan sistem"""
        if not self.model_loaded:
            print("✗ Sistem tidak dapat berjalan karena model belum dilatih.")
            print("  Jalankan 08_retrain_model.py untuk melatih model\n")
            return
        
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
            
            if len(face_locations) > 0:
                # Proses setiap wajah
                for face_location in face_locations:
                    # Recognize wajah (kirim full frame + bbox, biarkan recognizer yang crop)
                    name, confidence = self.recognizer.recognize_face(frame, bbox=face_location)
                    
                    if name != "Unknown":
                        # Wajah dikenali
                        self._draw_face_box(frame, face_location, name, confidence, "recognized")
                        self._process_recognized_face(name, confidence)
                    else:
                        # Wajah tidak dikenali - tampilkan Unknown saja (tidak di-capture)
                        self._draw_face_box(frame, face_location, "Unknown", 0, "unknown")
            
            # Tampilkan info sistem
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            if self.model_loaded:
                cv2.putText(frame, f"Known: {self.recognizer.get_person_count()}", (10, 55),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Tampilkan frame
            cv2.imshow('Academic Attendance System', frame)
            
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
