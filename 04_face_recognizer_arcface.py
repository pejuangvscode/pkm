"""
04 - ArcFace Recognizer
Modul untuk mengenali wajah dari embedding yang sudah dilatih
Menggunakan cosine similarity untuk perbandingan
"""

import numpy as np
import config
from face_encoder_arcface import ArcFaceEncoder

class ArcFaceRecognizer:
    """Class untuk mengenali wajah menggunakan ArcFace"""
    
    def __init__(self):
        self.encoder = ArcFaceEncoder()
        self.known_embeddings = []
        self.known_names = []
        self.threshold = config.FACE_RECOGNITION_THRESHOLD
        
    def load_model(self, filepath=config.MODEL_FILE):
        """Load model yang sudah dilatih"""
        self.known_embeddings, self.known_names = self.encoder.load_encodings(filepath)
        return len(self.known_embeddings) > 0
    
    def cosine_similarity(self, embedding1, embedding2):
        """
        Hitung cosine similarity antara dua embedding
        
        Returns:
            Similarity score (0-1, semakin tinggi semakin mirip)
        """
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        similarity = dot_product / (norm1 * norm2)
        return similarity
    
    def recognize_face(self, face_img):
        """
        Mengenali satu wajah dari gambar
        
        Args:
            face_img: Gambar wajah (BGR format)
            
        Returns:
            (name, confidence) tuple
        """
        if len(self.known_embeddings) == 0:
            return ("Unknown", 0.0)
        
        # Get embedding dari wajah
        embedding = self.encoder.get_embedding(face_img)
        
        if embedding is None:
            return ("Unknown", 0.0)
        
        # Hitung similarity dengan semua wajah yang dikenal
        similarities = []
        for known_embedding in self.known_embeddings:
            sim = self.cosine_similarity(embedding, known_embedding)
            similarities.append(sim)
        
        # Cari yang paling mirip
        best_match_idx = np.argmax(similarities)
        best_similarity = similarities[best_match_idx]
        
        # Cek threshold
        if best_similarity > (1 - self.threshold):  # Convert threshold ke similarity
            name = self.known_names[best_match_idx]
            confidence = best_similarity
        else:
            name = "Unknown"
            confidence = 0.0
        
        return (name, confidence)
    
    def recognize_faces(self, face_images):
        """
        Mengenali multiple wajah
        
        Args:
            face_images: List of face images (BGR format)
            
        Returns:
            List of (name, confidence) tuples
        """
        results = []
        for face_img in face_images:
            result = self.recognize_face(face_img)
            results.append(result)
        
        return results
    
    def get_person_count(self):
        """Mendapatkan jumlah orang yang dikenal"""
        return len(set(self.known_names))

# Testing
if __name__ == "__main__":
    import cv2
    from face_detector_yolo import YOLOFaceDetector
    import time
    
    print("=== Test ArcFace Recognizer ===\n")
    
    # Load model
    recognizer = ArcFaceRecognizer()
    if not recognizer.load_model():
        print("⚠ Model belum dilatih! Jalankan 03_face_encoder_arcface.py terlebih dahulu")
        exit()
    
    print(f"✓ Model loaded: {recognizer.get_person_count()} orang dikenal\n")
    print("Tekan 'q' untuk keluar\n")
    
    # Setup detector dan kamera
    detector = YOLOFaceDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    frame_count = 0
    fps_time = time.time()
    fps = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Hitung FPS
        frame_count += 1
        if frame_count % 10 == 0:
            current_time = time.time()
            fps = 10 / (current_time - fps_time)
            fps_time = current_time
        
        # Deteksi wajah
        face_locations = detector.detect_faces(frame)
        
        if len(face_locations) > 0:
            # Get face images
            face_images = detector.get_face_images(frame, face_locations)
            
            # Recognize wajah
            results = recognizer.recognize_faces(face_images)
            
            # Tampilkan hasil
            for (top, right, bottom, left), (name, confidence) in zip(face_locations, results):
                color = config.BOX_COLOR_KNOWN if name != "Unknown" else config.BOX_COLOR_UNKNOWN
                
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                
                # Label dengan confidence
                label = f"{name} ({confidence:.2f})" if name != "Unknown" else "Unknown"
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, -1)
                cv2.putText(frame, label, (left + 6, bottom - 6),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, config.TEXT_COLOR, 2)
        
        # Info
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        cv2.imshow('ArcFace Recognizer Test', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("\n✓ Test selesai")
