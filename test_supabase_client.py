#!/usr/bin/env python3
"""
Test Supabase Client Connection
================================

Script ini untuk test koneksi ke Supabase menggunakan Supabase Python Client
yang lebih mudah daripada raw PostgreSQL connection.

CARA SETUP:
1. Buka Supabase Dashboard: https://supabase.com/dashboard
2. Pilih project Anda
3. Klik Settings (kiri bawah) → API
4. Copy:
   - Project URL → paste ke SUPABASE_URL di .env
   - Project API keys → "anon public" → paste ke SUPABASE_KEY di .env
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

print("="*70)
print("SUPABASE CLIENT CONNECTION TEST")
print("="*70)

# Validate credentials
if not SUPABASE_URL or SUPABASE_URL == "your_supabase_url_here":
    print("\n❌ SUPABASE_URL belum diisi di file .env!")
    print("\nCara mendapatkan SUPABASE_URL:")
    print("1. Buka: https://supabase.com/dashboard")
    print("2. Pilih project Anda")
    print("3. Settings → API")
    print("4. Copy 'Project URL'")
    print("5. Paste ke .env sebagai SUPABASE_URL")
    exit(1)

if not SUPABASE_KEY or SUPABASE_KEY == "your_anon_key_here":
    print("\n❌ SUPABASE_KEY belum diisi di file .env!")
    print("\nCara mendapatkan SUPABASE_KEY:")
    print("1. Buka: https://supabase.com/dashboard")
    print("2. Pilih project Anda")
    print("3. Settings → API")
    print("4. Copy 'anon public' key (atau 'service_role' untuk full access)")
    print("5. Paste ke .env sebagai SUPABASE_KEY")
    exit(1)

print(f"\n✓ SUPABASE_URL: {SUPABASE_URL}")
print(f"✓ SUPABASE_KEY: {SUPABASE_KEY[:20]}...{SUPABASE_KEY[-10:]}")

# Try to connect
print("\nConnecting to Supabase...")
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✓ Supabase client created successfully!")
    
    # Test 1: Check if we can access the database
    print("\n" + "="*70)
    print("TEST 1: List Tables")
    print("="*70)
    
    # Try to query a simple table or get table list
    # Note: Supabase client doesn't have direct "list tables" method
    # We need to try querying known tables
    
    tables_to_check = ['users', 'courses', 'schedules', 'enrollments', 'attendances', 
                       'jemaat', 'students', 'ibadah', 'kehadiran']
    
    found_tables = []
    for table in tables_to_check:
        try:
            result = supabase.table(table).select("*", count='exact').limit(0).execute()
            count = result.count if hasattr(result, 'count') else 0
            found_tables.append((table, count))
            print(f"  ✓ Table '{table}' exists ({count} records)")
        except Exception as e:
            if "relation" in str(e).lower() or "does not exist" in str(e).lower():
                print(f"  - Table '{table}' not found")
            else:
                print(f"  ⚠ Error checking '{table}': {str(e)[:50]}")
    
    if not found_tables:
        print("\n⚠ WARNING: Tidak ada table yang ditemukan!")
        print("   Kemungkinan:")
        print("   1. Database masih kosong (belum ada table)")
        print("   2. API Key tidak punya permission untuk akses table")
        print("   3. Row Level Security (RLS) enabled tapi belum setup policy")
        print("\n   SOLUSI:")
        print("   - Jalankan SQL schema: academic_database_schema.sql")
        print("   - Atau disable RLS untuk testing: ALTER TABLE table_name DISABLE ROW LEVEL SECURITY;")
    else:
        print(f"\n✓ Found {len(found_tables)} tables!")
        
        # Test 2: Try to find Prabowo
        print("\n" + "="*70)
        print("TEST 2: Search for Prabowo Subianto")
        print("="*70)
        
        prabowo_found = False
        for table_name, count in found_tables:
            try:
                # Try different column names for name
                for name_col in ['full_name', 'nama', 'name', 'student_name']:
                    try:
                        result = supabase.table(table_name)\
                            .select("*")\
                            .ilike(name_col, '%prabowo%')\
                            .limit(5)\
                            .execute()
                        
                        if result.data:
                            print(f"\n✓ FOUND in table '{table_name}':")
                            for row in result.data:
                                print(f"  {row}")
                            prabowo_found = True
                            break
                    except:
                        continue
                        
                if prabowo_found:
                    break
                    
            except Exception as e:
                continue
        
        if not prabowo_found:
            print("\n⚠ Prabowo Subianto tidak ditemukan di database")
            print("   Kemungkinan:")
            print("   1. Data belum diinput")
            print("   2. Nama berbeda (cek spelling)")
            print("   3. RLS policy mencegah akses")
        
        # Test 3: Try to get current schedules
        if 'schedules' in [t[0] for t in found_tables]:
            print("\n" + "="*70)
            print("TEST 3: Current Schedules")
            print("="*70)
            
            try:
                from datetime import datetime
                current_day = datetime.now().strftime('%A')
                
                result = supabase.table('schedules')\
                    .select("*")\
                    .eq('day', current_day)\
                    .limit(10)\
                    .execute()
                
                if result.data:
                    print(f"\n✓ Schedules for {current_day}:")
                    for schedule in result.data:
                        print(f"  {schedule}")
                else:
                    print(f"\n- No schedules found for {current_day}")
                    
            except Exception as e:
                print(f"\n⚠ Error getting schedules: {str(e)[:100]}")
    
    print("\n" + "="*70)
    print("✓ CONNECTION TEST COMPLETE!")
    print("="*70)
    print("\nSupabase Client is working correctly!")
    print("You can now use academic_db_manager.py with Supabase Client")
    
except Exception as e:
    print(f"\n✗ CONNECTION FAILED!")
    print(f"Error: {str(e)}\n")
    
    error_str = str(e).lower()
    
    if "api key" in error_str or "unauthorized" in error_str:
        print("REASON: Invalid API Key")
        print("\nSOLUTION:")
        print("1. Buka Supabase Dashboard → Settings → API")
        print("2. Copy ulang API key yang benar:")
        print("   - 'anon public' untuk read-only access")
        print("   - 'service_role' untuk full access (JANGAN share!)")
        print("3. Update SUPABASE_KEY di .env")
        
    elif "url" in error_str or "project" in error_str:
        print("REASON: Invalid Project URL")
        print("\nSOLUTION:")
        print("1. Buka Supabase Dashboard")
        print("2. Pastikan project benar")
        print("3. Copy Project URL dari Settings → API")
        print("4. Format: https://PROJECT_REF.supabase.co")
        
    elif "paused" in error_str or "inactive" in error_str:
        print("REASON: Database Paused/Inactive")
        print("\nSOLUTION:")
        print("1. Buka Supabase Dashboard")
        print("2. Klik 'Restore' atau 'Resume' database")
        print("3. Tunggu 30-60 detik")
        print("4. Coba lagi")
    
    else:
        print("REASON: Unknown error")
        print("\nSOLUTION:")
        print("1. Check internet connection")
        print("2. Verify SUPABASE_URL dan SUPABASE_KEY di .env")
        print("3. Cek status Supabase di: https://status.supabase.com/")
    
    print("\n" + "="*70)
