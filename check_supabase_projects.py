#!/usr/bin/env python3
"""
STEP-BY-STEP SUPABASE PROJECT VERIFICATION
==========================================

IKUTI LANGKAH INI DENGAN TELITI:

1. Buka browser ke: https://supabase.com/dashboard/projects

2. Anda akan lihat list semua project Supabase Anda

3. Untuk SETIAP project yang ada:
   - Klik project tersebut
   - Lihat URL di browser, contoh:
     https://supabase.com/dashboard/project/abc123xyz/
     
   - Project Reference adalah: abc123xyz
   
4. Cari project yang berisi data Prabowo Subianto:
   - Klik project
   - Klik "Table Editor" di sidebar kiri
   - Cari table bernama "users" atau "jemaat" atau sejenisnya
   - Buka table tersebut, cari nama "Prabowo Subianto"
   
5. Jika database PAUSED/INACTIVE:
   - Akan ada badge merah/orange di atas
   - Klik tombol "Restore" atau "Resume"
   - Tunggu 30-60 detik sampai status jadi "Active" (hijau)

6. Setelah ketemu project yang benar:
   - Klik Settings (kiri bawah)
   - Klik Database
   - Scroll ke "Connection String"
   - Pilih mode "Transaction" (bukan Session)
   - Klik "Copy" untuk copy full connection string
   
7. Paste connection string di sini:
"""

print(__doc__)

# Get project reference from user
project_ref = input("\nMasukkan PROJECT REFERENCE yang benar: ").strip()

if not project_ref:
    print("\n❌ Project reference tidak boleh kosong!")
    exit(1)

# Get password
password = input("Masukkan DATABASE PASSWORD: ").strip()

if not password:
    print("\n❌ Password tidak boleh kosong!")
    exit(1)

# Try different connection formats
print("\n" + "="*70)
print("TESTING CONNECTIONS...")
print("="*70)

import psycopg2
from psycopg2 import OperationalError

# Format 1: Transaction Pooler aws-0
formats = [
    {
        "name": "Transaction Pooler (aws-0, port 6543)",
        "url": f"postgresql://postgres.{project_ref}:{password}@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"
    },
    {
        "name": "Transaction Pooler (aws-1, port 6543)",
        "url": f"postgresql://postgres.{project_ref}:{password}@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres"
    },
    {
        "name": "Session Pooler (aws-0, port 5432)",
        "url": f"postgresql://postgres.{project_ref}:{password}@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres"
    },
    {
        "name": "Direct Connection (port 5432)",
        "url": f"postgresql://postgres:{password}@db.{project_ref}.supabase.co:5432/postgres"
    },
]

working_url = None

for i, fmt in enumerate(formats, 1):
    print(f"\n[{i}/{len(formats)}] Testing {fmt['name']}...")
    print(f"URL: {fmt['url'][:50]}...")
    
    try:
        conn = psycopg2.connect(fmt['url'], connect_timeout=10)
        cursor = conn.cursor()
        
        # Test query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()[0]
        
        print(f"✓ CONNECTION SUCCESS!")
        print(f"  Database: {db_name}")
        print(f"  PostgreSQL: {version[:50]}...")
        
        # Try to query users table
        try:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name;
            """)
            tables = cursor.fetchall()
            print(f"  Tables found: {len(tables)}")
            if tables:
                print(f"  Sample tables: {', '.join([t[0] for t in tables[:5]])}")
                
            # Check for Prabowo
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('users', 'jemaat', 'students');
            """)
            user_tables = cursor.fetchall()
            
            if user_tables:
                for table in user_tables:
                    table_name = table[0]
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                    count = cursor.fetchone()[0]
                    print(f"  Table '{table_name}': {count} records")
                    
                    # Try to find Prabowo
                    cursor.execute(f"""
                        SELECT * FROM {table_name} 
                        WHERE full_name ILIKE '%prabowo%' 
                        OR nama ILIKE '%prabowo%'
                        LIMIT 1;
                    """)
                    prabowo = cursor.fetchone()
                    if prabowo:
                        print(f"  ✓ FOUND PRABOWO in {table_name}!")
                        print(f"    Data: {prabowo}")
        except Exception as e:
            print(f"  ⚠ Could not query tables: {e}")
        
        cursor.close()
        conn.close()
        
        working_url = fmt['url']
        break
        
    except OperationalError as e:
        error_msg = str(e)
        print(f"✗ FAILED: {error_msg[:100]}")
        
        if "Tenant or user not found" in error_msg:
            print("  → Project reference salah atau database tidak ada")
        elif "password authentication failed" in error_msg:
            print("  → Password salah")
        elif "timeout" in error_msg.lower():
            print("  → Connection timeout, coba lagi")
    except Exception as e:
        print(f"✗ ERROR: {str(e)[:100]}")

print("\n" + "="*70)
if working_url:
    print("✓ WORKING CONNECTION FOUND!")
    print("="*70)
    print(f"\nConnection String:\n{working_url}\n")
    
    # Update .env file
    update_env = input("Update .env file dengan connection string ini? (y/n): ").strip().lower()
    if update_env == 'y':
        with open('.env', 'r') as f:
            env_content = f.read()
        
        # Update DATABASE_URL
        import re
        new_content = re.sub(
            r'DATABASE_URL=.*',
            f'DATABASE_URL={working_url}',
            env_content
        )
        new_content = re.sub(
            r'DB_PASSWORD=.*',
            f'DB_PASSWORD={password}',
            new_content
        )
        
        with open('.env', 'w') as f:
            f.write(new_content)
        
        print("\n✓ .env file updated!")
        print("\nSekarang jalankan: python verify_academic_setup.py")
else:
    print("✗ NO WORKING CONNECTION")
    print("="*70)
    print("\nKEMUNGKINAN PENYEBAB:")
    print("1. Project reference SALAH - cek lagi di dashboard")
    print("2. Database PAUSED - klik Resume di dashboard")
    print("3. Password SALAH - reset dan coba lagi")
    print("4. Database TIDAK ADA - buat database baru")
    print("\nULANGI langkah 1-6 di atas dengan lebih teliti!")
