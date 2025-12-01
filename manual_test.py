"""
Manual Connection Test - Paste connection string langsung dari Supabase
"""
import psycopg2

print("=" * 70)
print("MANUAL CONNECTION TEST")
print("=" * 70)
print("\n1. Buka Supabase Dashboard")
print("2. Settings → Database → Connection String")
print("3. Pilih 'Transaction' mode")
print("4. Copy FULL connection string")
print("\nPaste connection string di bawah ini:\n")

# PASTE CONNECTION STRING ANDA DI SINI (ganti string di bawah):
CONNECTION_STRING = "postgresql://postgres.cioxpsttwaltmiblakrg:AJKowcsFDor2P6ao@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"

print(f"Testing: {CONNECTION_STRING[:80]}...\n")

try:
    print("Connecting...")
    conn = psycopg2.connect(CONNECTION_STRING)
    
    print("✓ Connected successfully!\n")
    
    cur = conn.cursor()
    
    # Test queries
    cur.execute("SELECT version()")
    version = cur.fetchone()[0]
    print(f"PostgreSQL Version: {version[:50]}...\n")
    
    cur.execute("SELECT current_database(), current_user")
    db_info = cur.fetchone()
    print(f"Database: {db_info[0]}")
    print(f"User: {db_info[1]}\n")
    
    # Check tables
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        ORDER BY table_name
    """)
    tables = cur.fetchall()
    
    if tables:
        print(f"Tables found ({len(tables)}):")
        for table in tables:
            print(f"  - {table[0]}")
            
        # Check if it's the right database (has users table with Prabowo)
        if any('users' in str(t[0]).lower() for t in tables):
            print("\n✓ Found 'users' table")
            
            try:
                cur.execute("SELECT user_id, full_name, nim FROM users LIMIT 5")
                users = cur.fetchall()
                
                if users:
                    print(f"\nSample users ({len(users)}):")
                    for user in users:
                        print(f"  - {user[1]} (NIM: {user[2]}, ID: {user[0]})")
                        
                    # Check for Prabowo
                    cur.execute("SELECT COUNT(*) FROM users WHERE full_name LIKE '%Prabowo%'")
                    prabowo_count = cur.fetchone()[0]
                    
                    if prabowo_count > 0:
                        print(f"\n🎉 FOUND PRABOWO! This is the correct database!")
                    else:
                        print(f"\n⚠️ Prabowo not found. Wrong database?")
                else:
                    print("\n  (no users yet)")
                    
            except Exception as e:
                print(f"\n  Error querying users: {e}")
    else:
        print("No tables found - database is empty")
        print("\n⚠️ You need to run the SQL schema first:")
        print("   psql 'CONNECTION_STRING' -f academic_database_schema.sql")
    
    cur.close()
    conn.close()
    
    print("\n" + "=" * 70)
    print("✅ CONNECTION SUCCESSFUL!")
    print("=" * 70)
    print("\nUpdate your .env file with:")
    print(f"DATABASE_URL={CONNECTION_STRING}")
    
except psycopg2.OperationalError as e:
    print(f"✗ Connection failed!")
    print(f"\nError: {e}\n")
    
    if "password authentication failed" in str(e):
        print("REASON: Wrong password")
        print("\nSOLUTION:")
        print("1. Go to Supabase Dashboard → Settings → Database")
        print("2. Click 'Reset database password'")
        print("3. Copy the NEW password")
        print("4. Update CONNECTION_STRING in this file")
        
    elif "could not translate host name" in str(e):
        print("REASON: Wrong project reference")
        print("\nSOLUTION:")
        print("1. Check your Supabase project URL")
        print("2. Project ref is in URL: supabase.com/dashboard/project/[PROJECT_REF]")
        print("3. Update CONNECTION_STRING in this file")
        
    elif "timeout" in str(e) or "refused" in str(e):
        print("REASON: Database paused or network issue")
        print("\nSOLUTION:")
        print("1. Open Supabase Dashboard")
        print("2. Check if database is paused (green indicator)")
        print("3. Click 'Restore' if paused")
        print("4. Wait 30 seconds and try again")
        
    else:
        print("REASON: Unknown connection error")
        print("\nSOLUTION:")
        print("1. Copy EXACT connection string from Supabase Dashboard")
        print("2. Settings → Database → Connection String → Transaction")
        print("3. Paste it in this file (replace CONNECTION_STRING)")
        print("4. Run: python manual_test.py")

except Exception as e:
    print(f"✗ Unexpected error: {e}")

print("=" * 70)
