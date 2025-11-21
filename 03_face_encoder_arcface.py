"""
03 - ArcFace Encoder
Modul untuk membuat dan menyimpan embedding wajah menggunakan ArcFace
ArcFace lebih ringan dan akurat dibanding face_recognition
"""

import cv2
import numpy as np
import pickle
import os
from pathlib import Path
import config
from insightface.app import FaceAnalysis

class ArcFaceEncoder:
    """Class untuk encoding wajah menggunakan ArcFace dari InsightFace"""
    
    def __init__(self):
        print("Loading ArcFace model...")
        self.app = FaceAnalysis(
            name=config.ARCFACE_MODEL,
            providers=['CUDAExecutionProvider', 'CPUExecutionProvider'] if config.USE_GPU else ['CPUExecutionProvider']
        )
        self.app.prepare(ctx_id=0 if config.USE_GPU else -1, det_size=(640, 640))
        print("✓ ArcFace model loaded")
        
        self.known_embeddings = []
        self.known_names = []
        
    def get_embedding(self, face_img):
        """
        Mendapatkan embedding dari gambar wajah
        
        Args:
            face_img: Gambar wajah (BGR format)
            
        Returns:
            Embedding vector (512-d) atau None jika tidak ada wajah
        """
        # Convert BGR to RGB
        rgb_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        
        # Detect and get embedding
        faces = self.app.get(rgb_img)
        
        if len(faces) == 0:
            return None
        
        # Ambil wajah dengan confidence tertinggi
        face = max(faces, key=lambda x: x.det_score)
        
        return face.embedding
    
    def encode_faces_from_directory(self, directory=config.FACES_DIR):
        """
        Encode semua wajah dari direktori
        
        Struktur direktori:
        faces/
            nama_orang_1/
                foto1.jpg
                foto2.jpg
            nama_orang_2/
                foto1.jpg
        
        Args:
            directory: Path ke direktori yang berisi folder per orang
        """
        print(f"Memproses wajah dari: {directory}\n")
        
        known_embeddings = []
        known_names = []
        
        # Iterasi setiap folder (setiap orang)
        for person_dir in Path(directory).iterdir():
            if not person_dir.is_dir():
                continue
                
            person_name = person_dir.name
            print(f"Memproses: {person_name}")
            
            image_count = 0
            encoding_count = 0
            
            # Iterasi setiap foto dalam folder orang tersebut
            for image_path in person_dir.glob("*.jpg"):
                image_count += 1
                
                # Load gambar
                image = cv2.imread(str(image_path))
                
                if image is None:
                    print(f"  ⚠ Gagal membaca {image_path.name}")
                    continue
                
                # Get embedding
                embedding = self.get_embedding(image)
                
                if embedding is not None:
                    known_embeddings.append(embedding)
                    known_names.append(person_name)
                    encoding_count += 1
                else:
                    print(f"  ⚠ Tidak ada wajah terdeteksi di {image_path.name}")
            
            print(f"  ✓ {encoding_count}/{image_count} gambar berhasil diencode\n")
        
        self.known_embeddings = known_embeddings
        self.known_names = known_names
        
        print(f"Total: {len(known_embeddings)} embedding dari {len(set(known_names))} orang")
        return known_embeddings, known_names
    
    def save_encodings(self, filepath=config.MODEL_FILE):
        """Simpan embeddings ke file"""
        data = {
            "embeddings": self.known_embeddings,
            "names": self.known_names
        }
        
        with open(filepath, "wb") as f:
            pickle.dump(data, f)
        
        print(f"\n✓ Embeddings disimpan ke: {filepath}")
    
    def load_encodings(self, filepath=config.MODEL_FILE):
        """Load embeddings dari file"""
        if not os.path.exists(filepath):
            print(f"⚠ File {filepath} tidak ditemukan")
            return [], []
        
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        
        self.known_embeddings = data["embeddings"]
        self.known_names = data["names"]
        
        print(f"✓ Loaded {len(self.known_embeddings)} embeddings dari {filepath}")
        return self.known_embeddings, self.known_names

# Testing dan Training
if __name__ == "__main__":
    print("=== ArcFace Encoder - Training Model ===\n")
    
    encoder = ArcFaceEncoder()
    
    # Cek apakah ada data
    if not os.path.exists(config.FACES_DIR) or len(list(Path(config.FACES_DIR).iterdir())) == 0:
        print(f"⚠ Direktori {config.FACES_DIR} kosong!")
        print(f"\nSilakan tambahkan foto dengan struktur:")
        print(f"{config.FACES_DIR}/")
        print(f"  nama_orang_1/")
        print(f"    foto1.jpg")
        print(f"    foto2.jpg")
        print(f"  nama_orang_2/")
        print(f"    foto1.jpg")
    else:
        # Encode semua wajah
        encoder.encode_faces_from_directory()
        
        # Simpan model
        if len(encoder.known_embeddings) > 0:
            encoder.save_encodings()
            print("\n✓ Training selesai!")
        else:
            print("\n⚠ Tidak ada embedding yang berhasil dibuat")
