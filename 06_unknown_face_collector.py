"""
06 - Unknown Face Collector
Modul untuk mengumpulkan frame wajah yang tidak dikenali
untuk nantinya dilatih
"""

import cv2
import os
from datetime import datetime
from pathlib import Path
import config

class UnknownFaceCollector:
    """Class untuk mengumpulkan wajah yang tidak dikenali"""
    
    def __init__(self):
        self.unknown_dir = config.UNKNOWN_DIR
        self.frames_to_capture = config.FRAMES_TO_CAPTURE
        self.capture_interval = config.CAPTURE_INTERVAL
        self.min_frames = config.MIN_FRAMES_FOR_TRAINING
        
        # State untuk setiap wajah yang sedang di-capture
        self.active_captures = {}  # {person_id: {'frames': [], 'count': 0, 'interval_counter': 0}}
        self.next_person_id = 0
        
    def start_capture(self, person_id=None):
        """
        Mulai capture untuk wajah baru
        
        Args:
            person_id: ID unik untuk orang ini. Jika None, akan auto-generate
            
        Returns:
            person_id yang digunakan
        """
        if person_id is None:
            person_id = f"unknown_{self.next_person_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.next_person_id += 1
        
        self.active_captures[person_id] = {
            'frames': [],
            'count': 0,
            'interval_counter': 0,
            'session_dir': None
        }
        
        return person_id
    
    def add_frame(self, person_id, frame, face_location):
        """
        Tambahkan frame untuk person_id tertentu
        
        Args:
            person_id: ID orang yang sedang di-capture
            frame: Frame dari kamera
            face_location: Lokasi wajah (top, right, bottom, left)
            
        Returns:
            True jika frame ditambahkan, False jika skip (interval)
        """
        if person_id not in self.active_captures:
            return False
        
        capture_data = self.active_captures[person_id]
        
        # Cek interval
        capture_data['interval_counter'] += 1
        if capture_data['interval_counter'] < self.capture_interval:
            return False
        
        # Reset interval counter
        capture_data['interval_counter'] = 0
        
        # Simulate capture untuk setiap detected face
        for i, (top, right, bottom, left) in enumerate(face_locations):
            height, width = frame.shape[:2]
            
            # Calculate face dimensions
            face_width = right - left
            face_height = bottom - top
            
            # Make square crop - FACE ONLY
            # Jika height > width * 1.3, berarti YOLO deteksi termasuk badan
            # Kita ambil hanya bagian atas (wajah)
            if face_height > face_width * 1.3:
                # Crop hanya bagian wajah (atas) dengan tinggi = lebar * 1.2
                face_height = int(face_width * 1.2)  # Sedikit lebih tinggi untuk kepala penuh
                bottom = top + face_height
            
            # Convert to int and ensure within bounds
            top = max(0, int(top))
            left = max(0, int(left))
            bottom = min(height, int(bottom))
            right = min(width, int(right))
            
            # Crop FACE ONLY
            face_image = frame[top:bottom, left:right].copy()        # Tambahkan ke list
        capture_data['frames'].append(face_image)
        capture_data['count'] += 1
        
        return True
    
    def is_capture_complete(self, person_id):
        """Cek apakah capture sudah selesai"""
        if person_id not in self.active_captures:
            return False
        
        return self.active_captures[person_id]['count'] >= self.frames_to_capture
    
    def get_capture_progress(self, person_id):
        """
        Mendapatkan progress capture
        
        Returns:
            (current_count, total_needed, percentage)
        """
        if person_id not in self.active_captures:
            return (0, self.frames_to_capture, 0.0)
        
        count = self.active_captures[person_id]['count']
        percentage = (count / self.frames_to_capture) * 100
        
        return (count, self.frames_to_capture, percentage)
    
    def save_captured_faces(self, person_id, name=None):
        """
        Simpan wajah yang sudah di-capture
        
        Args:
            person_id: ID orang yang di-capture
            name: Nama untuk folder (opsional, default pakai person_id)
            
        Returns:
            Path ke folder yang berisi wajah, atau None jika gagal
        """
        if person_id not in self.active_captures:
            return None
        
        capture_data = self.active_captures[person_id]
        
        # Cek minimum frames
        if capture_data['count'] < self.min_frames:
            print(f"⚠ Tidak cukup frame: {capture_data['count']}/{self.min_frames}")
            return None
        
        # Buat folder
        if name is None:
            name = person_id
        
        session_dir = os.path.join(self.unknown_dir, name)
        os.makedirs(session_dir, exist_ok=True)
        
        # Simpan semua frame
        for idx, face_image in enumerate(capture_data['frames']):
            filename = f"face_{idx:03d}.jpg"
            filepath = os.path.join(session_dir, filename)
            cv2.imwrite(filepath, face_image)
        
        capture_data['session_dir'] = session_dir
        
        print(f"✓ {capture_data['count']} frame disimpan ke: {session_dir}")
        
        return session_dir
    
    def cancel_capture(self, person_id):
        """Batalkan capture untuk person_id"""
        if person_id in self.active_captures:
            del self.active_captures[person_id]
    
    def get_active_captures(self):
        """Mendapatkan list person_id yang sedang di-capture"""
        return list(self.active_captures.keys())

# Testing
if __name__ == "__main__":
    from face_detector_yolo import YOLOFaceDetector
    
    print("=== Test Unknown Face Collector ===\n")
    print("Sistem akan capture wajah yang terdeteksi")
    print(f"Akan mengambil {config.FRAMES_TO_CAPTURE} frame")
    print("Tekan 'q' untuk keluar\n")
    
    collector = UnknownFaceCollector()
    detector = YOLOFaceDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    person_id = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Deteksi wajah
        face_locations = detector.detect_faces(frame)
        
        if len(face_locations) > 0:
            # Ambil wajah pertama
            face_location = face_locations[0]
            top, right, bottom, left = face_location
            
            # Mulai capture jika belum ada
            if person_id is None:
                person_id = collector.start_capture()
                print(f"Mulai capture: {person_id}")
            
            # Tambah frame
            if collector.add_frame(person_id, frame, face_location):
                current, total, percentage = collector.get_capture_progress(person_id)
                print(f"Progress: {current}/{total} ({percentage:.1f}%)")
            
            # Gambar kotak
            color = config.BOX_COLOR_CAPTURING
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Tampilkan progress
            current, total, percentage = collector.get_capture_progress(person_id)
            label = f"Capturing: {current}/{total}"
            cv2.putText(frame, label, (left, top - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Cek jika selesai
            if collector.is_capture_complete(person_id):
                save_path = collector.save_captured_faces(person_id)
                print(f"\n✓ Capture selesai! Disimpan di: {save_path}\n")
                person_id = None  # Reset untuk capture berikutnya
        
        cv2.imshow('Unknown Face Collector Test', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("\n✓ Test selesai")
