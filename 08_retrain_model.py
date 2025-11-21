"""
08 - Retrain Model
Script untuk melatih ulang model dengan wajah baru yang sudah di-capture
"""

import os
import shutil
from pathlib import Path
import config
from face_encoder_arcface import ArcFaceEncoder

def move_unknown_to_faces():
    """
    Pindahkan folder dari unknown ke faces setelah diberi nama
    """
    print("=== Pindahkan Wajah Unknown ke Dataset ===\n")
    
    if not os.path.exists(config.UNKNOWN_DIR):
        print(f"⚠ Direktori {config.UNKNOWN_DIR} tidak ditemukan")
        return
    
    unknown_folders = [f for f in Path(config.UNKNOWN_DIR).iterdir() if f.is_dir()]
    
    if len(unknown_folders) == 0:
        print("Tidak ada wajah unknown yang perlu diproses")
        return
    
    print(f"Ditemukan {len(unknown_folders)} folder wajah unknown:\n")
    
    for idx, folder in enumerate(unknown_folders, 1):
        print(f"{idx}. {folder.name}")
    
    print("\nPilihan:")
    print("1. Proses satu per satu (beri nama)")
    print("2. Proses semua (gunakan nama folder existing)")
    print("3. Skip / Keluar")
    
    choice = input("\nPilihan (1/2/3): ").strip()
    
    if choice == "1":
        # Proses satu per satu
        for folder in unknown_folders:
            print(f"\nFolder: {folder.name}")
            print(f"Jumlah foto: {len(list(folder.glob('*.jpg')))}")
            
            action = input("Aksi (n=beri nama, s=skip, q=quit): ").strip().lower()
            
            if action == 'q':
                break
            elif action == 's':
                continue
            elif action == 'n':
                new_name = input("Nama orang: ").strip()
                if new_name:
                    dest = Path(config.FACES_DIR) / new_name
                    
                    # Jika folder sudah ada, pindahkan file ke dalamnya
                    if dest.exists():
                        for img in folder.glob('*.jpg'):
                            shutil.copy2(img, dest)
                        shutil.rmtree(folder)
                        print(f"✓ Foto ditambahkan ke {new_name}")
                    else:
                        shutil.move(str(folder), str(dest))
                        print(f"✓ Folder dipindahkan sebagai {new_name}")
    
    elif choice == "2":
        # Proses semua
        for folder in unknown_folders:
            dest = Path(config.FACES_DIR) / folder.name
            
            if dest.exists():
                for img in folder.glob('*.jpg'):
                    shutil.copy2(img, dest)
                shutil.rmtree(folder)
                print(f"✓ {folder.name}: foto ditambahkan")
            else:
                shutil.move(str(folder), str(dest))
                print(f"✓ {folder.name}: folder dipindahkan")
    
    print("\n✓ Selesai memproses wajah unknown")

def retrain_model():
    """Latih ulang model dengan semua data"""
    print("\n=== Melatih Ulang Model (ArcFace) ===\n")
    
    encoder = ArcFaceEncoder()
    encoder.encode_faces_from_directory()
    
    if len(encoder.known_embeddings) > 0:
        encoder.save_encodings()
        print("\n✓ Model berhasil dilatih ulang!")
        return True
    else:
        print("\n⚠ Tidak ada encoding yang berhasil dibuat")
        return False

def main():
    print("=== Retrain Model - GKI Karawaci ===\n")
    print("Script ini akan:")
    print("1. Memproses wajah unknown (pindah ke dataset)")
    print("2. Melatih ulang model dengan data terbaru\n")
    
    proceed = input("Lanjutkan? (y/n): ").strip().lower()
    if proceed != 'y':
        print("Dibatalkan")
        return
    
    # Step 1: Proses unknown faces
    move_unknown_to_faces()
    
    # Step 2: Retrain model
    if retrain_model():
        print("\n" + "="*50)
        print("Model siap digunakan!")
        print("Jalankan 07_main_system.py untuk memulai sistem")
        print("="*50)

if __name__ == "__main__":
    main()
