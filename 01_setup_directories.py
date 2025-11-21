"""
01 - Setup Direktori
Membuat struktur folder yang diperlukan untuk sistem presensi
"""

import os
import config

def setup_directories():
    """Membuat direktori yang diperlukan"""
    directories = [
        config.DATA_DIR,
        config.FACES_DIR,
        config.UNKNOWN_DIR,
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Direktori '{directory}' sudah siap")
    
    print("\n✓ Semua direktori berhasil dibuat!")

if __name__ == "__main__":
    print("=== Setup Direktori Sistem Presensi GKI Karawaci ===\n")
    setup_directories()
