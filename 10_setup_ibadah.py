"""
10 - Setup Ibadah
Script untuk membuat data Ibadah di Supabase (optional)
Jalankan sekali saat pertama kali setup
"""

from supabase_manager import SupabaseManager
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

def create_ibadah():
    """Membuat data Ibadah baru di database"""
    
    # Input dari user
    print("=== Setup Ibadah Baru ===\n")
    
    jenis_kebaktian = input("Jenis Kebaktian (contoh: Minggu Pagi, Minggu Sore): ").strip()
    if not jenis_kebaktian:
        jenis_kebaktian = "Minggu Pagi"
    
    sesi_input = input("Sesi Ibadah (1, 2, 3, dst): ").strip()
    sesi_ibadah = int(sesi_input) if sesi_input else 1
    
    tanggal_input = input("Tanggal Ibadah (YYYY-MM-DD, kosongkan untuk hari ini): ").strip()
    if tanggal_input:
        tanggal_ibadah = datetime.strptime(tanggal_input, "%Y-%m-%d")
    else:
        tanggal_ibadah = datetime.now()
    
    # Generate ID
    id_ibadah = str(uuid.uuid4())
    
    print(f"\n=== Data Ibadah ===")
    print(f"ID: {id_ibadah}")
    print(f"Jenis: {jenis_kebaktian}")
    print(f"Sesi: {sesi_ibadah}")
    print(f"Tanggal: {tanggal_ibadah.strftime('%Y-%m-%d')}")
    
    confirm = input("\nSimpan ke database? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Dibatalkan")
        return None
    
    # Simpan ke database
    try:
        manager = SupabaseManager()
        conn = manager.get_connection()
        
        if not conn:
            print("✗ Gagal koneksi ke database")
            return None
        
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO "Ibadah" (id_ibadah, jenis_kebaktian, sesi_ibadah, tanggal_ibadah)
            VALUES (%s, %s, %s, %s)
        """, (id_ibadah, jenis_kebaktian, sesi_ibadah, tanggal_ibadah))
        
        conn.commit()
        cur.close()
        manager.return_connection(conn)
        
        print(f"\n✓ Ibadah berhasil dibuat dengan ID: {id_ibadah}")
        print(f"\nSalin ID ini ke file .env:")
        print(f"IBADAH_ID={id_ibadah}")
        
        return id_ibadah
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def list_ibadah():
    """Menampilkan daftar Ibadah yang ada"""
    try:
        manager = SupabaseManager()
        conn = manager.get_connection()
        
        if not conn:
            print("✗ Gagal koneksi ke database")
            return
        
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id_ibadah, jenis_kebaktian, sesi_ibadah, tanggal_ibadah
            FROM "Ibadah"
            ORDER BY tanggal_ibadah DESC
            LIMIT 10
        """)
        
        results = cur.fetchall()
        
        if not results:
            print("Tidak ada data Ibadah")
        else:
            print("\n=== Daftar Ibadah ===")
            for i, row in enumerate(results, 1):
                id_ibadah, jenis, sesi, tanggal = row
                print(f"{i}. {jenis} Sesi {sesi} - {tanggal.strftime('%Y-%m-%d')}")
                print(f"   ID: {id_ibadah}")
        
        cur.close()
        manager.return_connection(conn)
        
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    print("=== Setup Ibadah untuk Sistem Presensi ===\n")
    
    while True:
        print("\nPilihan:")
        print("1. Lihat daftar Ibadah")
        print("2. Buat Ibadah baru")
        print("3. Keluar")
        
        choice = input("\nPilih (1/2/3): ").strip()
        
        if choice == '1':
            list_ibadah()
        elif choice == '2':
            create_ibadah()
        elif choice == '3':
            print("Selesai")
            break
        else:
            print("Pilihan tidak valid")
