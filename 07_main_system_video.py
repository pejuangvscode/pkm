"""
07 - Main System Video (YOLO + ArcFace)
Sistem presensi otomatis GKI Karawaci untuk memproses VIDEO FILE
Menggunakan YOLO untuk deteksi dan ArcFace untuk recognition
"""

import cv2
import os
import time
import argparse
from datetime import datetime
import config
from face_detector_yolo import YOLOFaceDetector
from face_recognizer_arcface import ArcFaceRecognizer
from attendance_manager import AttendanceManager
from unknown_face_collector import UnknownFaceCollector

class AttendanceSystemVideo:
    """Sistem Presensi Otomatis dengan YOLO + ArcFace untuk Video"""
    
    def __init__(self):
        print("=== Inisialisasi Sistem Presensi GKI Karawaci (Video Mode) ===")
        print("Menggunakan YOLO + ArcFace (Optimized for Raspberry Pi)\n")
        
        # Inisialisasi komponen
        print("Loading YOLO detector...")
        self.detector = YOLOFaceDetector()
        
        print("Loading ArcFace recognizer...")
        self.recognizer = ArcFaceRecognizer()
        
        self.attendance_manager = AttendanceManager()
        self.unknown_collector = UnknownFaceCollector()
        
        # Load model
        print("Loading trained model...")
        if not self.recognizer.load_model():
            print("⚠ Model belum dilatih!")
            print("  Sistem akan tetap berjalan dan capture wajah unknown")
            self.model_loaded = False
        else:
            self.model_loaded = True
            print(f"✓ Model loaded: {self.recognizer.get_person_count()} orang dikenal")
        
        # State
        self.unknown_tracking = {}  # Track wajah unknown per frame
        self.notification_queue = []  # Queue untuk notifikasi
        
        print("\n✓ Sistem siap!\n")
    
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
    
    def _process_unknown_face(self, frame, face_location, face_image):
        """Proses wajah yang tidak dikenali - gunakan posisi + embedding (lebih efisien)"""
        
        # Cari tracking terdekat berdasarkan POSISI dulu (cepat)
        min_distance = float('inf')
        closest_key = None
        current_center = ((face_location[0] + face_location[2]) / 2, (face_location[1] + face_location[3]) / 2)
        
        # Cek semua tracking yang ada
        for key, data in list(self.unknown_tracking.items()):
            # Parse posisi dari key
            parts = key.split('_')
            if len(parts) >= 2:
                try:
                    tracked_top = int(parts[0])
                    tracked_right = int(parts[1])
                    tracked_center = ((tracked_top + face_location[2]) / 2, (tracked_right + face_location[3]) / 2)
                    
                    # Hitung jarak euclidean
                    distance = ((current_center[0] - tracked_center[0])**2 + 
                               (current_center[1] - tracked_center[1])**2) ** 0.5
                    
                    if distance < min_distance:
                        min_distance = distance
                        closest_key = key
                except:
                    pass
        
        # Jika ada tracking terdekat dalam radius 80 pixels
        if closest_key and min_distance < 80:
            # VERIFIKASI dengan embedding jika ada kandidat dekat
            if 'embedding' in self.unknown_tracking[closest_key] and self.unknown_tracking[closest_key]['embedding'] is not None:
                embedding = self.recognizer.encoder.get_embedding(face_image)
                if embedding is not None:
                    similarity = self.recognizer.cosine_similarity(embedding, self.unknown_tracking[closest_key]['embedding'])
                    # Jika similarity > 0.45, anggap sama
                    if similarity > 0.45:
                        location_key = closest_key
                    else:
                        # Wajah berbeda meski posisi dekat
                        location_key = f"{int(face_location[0])}_{int(face_location[1])}_{int(time.time()*1000)}"
                else:
                    location_key = closest_key
            else:
                location_key = closest_key
        else:
            # Buat tracking baru
            location_key = f"{int(face_location[0])}_{int(face_location[1])}_{int(time.time()*1000)}"
        
        if location_key not in self.unknown_tracking:
            # Mulai capture baru + generate embedding untuk tracking
            person_id = self.unknown_collector.start_capture()
            embedding = self.recognizer.encoder.get_embedding(face_image)
            self.unknown_tracking[location_key] = {
                'person_id': person_id,
                'last_seen': time.time(),
                'embedding': embedding if embedding is not None else None
            }
        
        tracking_data = self.unknown_tracking[location_key]
        person_id = tracking_data['person_id']
        tracking_data['last_seen'] = time.time()
        
        # Tambah frame
        self.unknown_collector.add_frame(person_id, frame, face_location)
        
        # Cek jika capture selesai
        if self.unknown_collector.is_capture_complete(person_id):
            save_path = self.unknown_collector.save_captured_faces(person_id)
            if save_path:
                self._add_notification("Capture selesai! Silakan latih ulang model", (0, 255, 255))
                print(f"\n✓ Wajah baru tersimpan: {save_path}")
                print("  Jalankan 03_face_encoder_arcface.py untuk melatih ulang model\n")
            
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
    
    def process_video(self, video_path, output_path=None, show_video=True):
        """
        Proses video file
        
        Args:
            video_path: Path ke file video
            output_path: Path untuk menyimpan video output (opsional)
            show_video: Tampilkan video saat processing (default True)
        """
        # Buka video
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"⚠ Gagal membuka video: {video_path}")
            return
        
        # Dapatkan info video
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"\n=== Info Video ===")
        print(f"File: {video_path}")
        print(f"Resolution: {width}x{height}")
        print(f"FPS: {fps}")
        print(f"Total frames: {total_frames}")
        print(f"Duration: {total_frames/fps:.2f} detik")
        print("="*50 + "\n")
        
        # Setup video writer jika ada output
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"Output akan disimpan ke: {output_path}\n")
        
        print("Memproses video...")
        print("Tekan 'q' untuk berhenti")
        print("Tekan 's' untuk melihat statistik\n")
        
        frame_count = 0
        start_time = time.time()
        processing_fps = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Hitung processing FPS setiap 30 frame
            if frame_count % 30 == 0:
                elapsed = time.time() - start_time
                processing_fps = 30 / elapsed
                start_time = time.time()
            
            # Deteksi wajah dengan YOLO
            face_locations = self.detector.detect_faces(frame)
            
            if len(face_locations) > 0 and self.model_loaded:
                # Get face images
                face_images = self.detector.get_face_images(frame, face_locations)
                
                # Recognize wajah dengan ArcFace
                results = self.recognizer.recognize_faces(face_images)
                
                # Proses setiap wajah
                for face_location, face_image, (name, confidence) in zip(face_locations, face_images, results):
                    if name != "Unknown":
                        # Wajah dikenali
                        self._draw_face_box(frame, face_location, name, confidence, "recognized")
                        self._process_recognized_face(name, confidence)
                    else:
                        # Wajah tidak dikenali - mulai capture
                        progress = self._process_unknown_face(frame, face_location, face_image)
                        if progress:
                            self._draw_face_box(frame, face_location, progress, 0, "capturing")
                        else:
                            self._draw_face_box(frame, face_location, "Unknown", 0, "unknown")
            
            elif len(face_locations) > 0 and not self.model_loaded:
                # Model belum di-load, tapi ada wajah - langsung capture
                face_images = self.detector.get_face_images(frame, face_locations)
                for face_location, face_image in zip(face_locations, face_images):
                    progress = self._process_unknown_face(frame, face_location, face_image)
                    if progress:
                        self._draw_face_box(frame, face_location, progress, 0, "capturing")
                    else:
                        self._draw_face_box(frame, face_location, "Unknown", 0, "unknown")
            
            # Cleanup tracking lama
            self._cleanup_old_tracking()
            
            # Tampilkan info sistem
            progress_pct = (frame_count / total_frames) * 100
            cv2.putText(frame, f"Progress: {frame_count}/{total_frames} ({progress_pct:.1f}%)", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            cv2.putText(frame, f"Processing FPS: {processing_fps:.1f}", (10, 55),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            if self.model_loaded:
                cv2.putText(frame, f"Known: {self.recognizer.get_person_count()}", (10, 80),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Tampilkan notifikasi
            self._draw_notifications(frame)
            
            # Simpan ke output video
            if writer:
                writer.write(frame)
            
            # Tampilkan frame
            if show_video:
                cv2.imshow('GKI Karawaci - Video Processing (YOLO+ArcFace)', frame)
                
                # Handle keyboard
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\nProcessing dihentikan oleh user")
                    break
                elif key == ord('s'):
                    self._show_statistics()
            
            # Progress update di console
            if frame_count % 100 == 0:
                print(f"Processed: {frame_count}/{total_frames} frames ({progress_pct:.1f}%)")
        
        # Cleanup
        cap.release()
        if writer:
            writer.release()
        cv2.destroyAllWindows()
        
        print(f"\n✓ Processing selesai!")
        print(f"Total frames processed: {frame_count}")
        if output_path:
            print(f"Video output: {output_path}")
        
        self._show_statistics()
    
    def _show_statistics(self):
        """Tampilkan statistik presensi hari ini"""
        print("\n" + "="*50)
        print("STATISTIK PRESENSI DARI VIDEO")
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
    parser = argparse.ArgumentParser(description='Sistem Presensi GKI Karawaci - Video Mode')
    parser.add_argument('video', type=str, help='Path ke file video input')
    parser.add_argument('-o', '--output', type=str, default=None, 
                       help='Path untuk menyimpan video output (opsional)')
    parser.add_argument('--no-display', action='store_true',
                       help='Jangan tampilkan video saat processing (untuk headless mode)')
    
    args = parser.parse_args()
    
    # Cek apakah file video ada
    if not os.path.exists(args.video):
        print(f"⚠ Error: File video tidak ditemukan: {args.video}")
        print("\nContoh penggunaan:")
        print("  python 07_main_system_video.py video.mp4")
        print("  python 07_main_system_video.py video.mp4 -o output.mp4")
        print("  python 07_main_system_video.py video.mp4 --no-display")
        exit(1)
    
    try:
        system = AttendanceSystemVideo()
        system.process_video(
            video_path=args.video,
            output_path=args.output,
            show_video=not args.no_display
        )
    except KeyboardInterrupt:
        print("\n\n✓ Program dihentikan oleh user")
    except Exception as e:
        print(f"\n⚠ Error: {e}")
        import traceback
        traceback.print_exc()
