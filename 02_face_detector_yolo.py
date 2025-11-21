"""
02 - YOLO Face Detector
Modul untuk deteksi wajah menggunakan YOLOv8
Lebih ringan dan akurat untuk Raspberry Pi
"""

import cv2
import numpy as np
from ultralytics import YOLO
import config
import os

class YOLOFaceDetector:
    """Class untuk mendeteksi wajah menggunakan YOLO"""
    
    def __init__(self):
        model_path = os.path.join(config.DATA_DIR, config.YOLO_MODEL)
        
        # Download model jika belum ada
        if not os.path.exists(model_path):
            print(f"Downloading YOLO model ke {model_path}...")
            # YOLOv8 akan auto-download, tapi kita gunakan pretrained untuk face
            # Kita akan load YOLOv8n standard dulu, nanti bisa fine-tune
            self.model = YOLO('yolov8n.pt')
            print("✓ Model loaded")
        else:
            self.model = YOLO(model_path)
        
        self.conf_threshold = config.FACE_DETECTION_THRESHOLD
        self.min_face_size = config.MIN_FACE_SIZE
        
        # Untuk tracking wajah antar frame
        self.prev_faces = []
        
    def detect_faces(self, frame):
        """
        Deteksi wajah dalam frame menggunakan YOLO
        
        Args:
            frame: Frame BGR dari OpenCV
            
        Returns:
            List of face locations (top, right, bottom, left)
        """
        # YOLO inference
        results = self.model(frame, verbose=False, conf=self.conf_threshold)
        
        face_locations = []
        
        # Parse hasil deteksi
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = box.conf[0].cpu().numpy()
                
                # Convert ke format (top, right, bottom, left)
                top = int(y1)
                right = int(x2)
                bottom = int(y2)
                left = int(x1)
                
                # Filter berdasarkan ukuran minimum
                width = right - left
                height = bottom - top
                
                if width >= self.min_face_size[0] and height >= self.min_face_size[1]:
                    face_locations.append((top, right, bottom, left))
        
        return face_locations
    
    def get_face_images(self, frame, face_locations):
        """
        Crop gambar wajah dari lokasi yang dideteksi
        
        Args:
            frame: Frame BGR dari OpenCV
            face_locations: List lokasi wajah
            
        Returns:
            List of cropped face images
        """
        face_images = []
        
        for (top, right, bottom, left) in face_locations:
            # Tambah margin sedikit
            margin = 10
            top = max(0, top - margin)
            left = max(0, left - margin)
            bottom = min(frame.shape[0], bottom + margin)
            right = min(frame.shape[1], right + margin)
            
            face_img = frame[top:bottom, left:right]
            face_images.append(face_img)
        
        return face_images

# Testing
if __name__ == "__main__":
    print("=== Test YOLO Face Detector ===\n")
    
    detector = YOLOFaceDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print("Tekan 'q' untuk keluar\n")
    
    frame_count = 0
    import time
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
        face_locations = detector.detect_faces(frame)
        
        # Gambar kotak di sekitar wajah
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, "Face", (left, top - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Tampilkan info
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Faces: {len(face_locations)}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow('YOLO Face Detector Test', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("\n✓ Test selesai")
