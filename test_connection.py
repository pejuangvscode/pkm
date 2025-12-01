"""
Test berbagai format connection string untuk Supabase
"""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Project details dari .env Anda
PROJECT_REF = "cioxpsttwaltmiblakrg"
PASSWORD = "AJKowcsFDor2P6ao"  # Ganti jika berbeda

print("=" * 70)
print("TESTING SUPABASE CONNECTION STRINGS")
print("=" * 70)

# Test berbagai format
connection_strings = [
    # Transaction pooler (port 6543) - aws-0
    {
        "name": "Transaction Pooler (aws-0, port 6543)",
        "url": f"postgresql://postgres.{PROJECT_REF}:{PASSWORD}@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"
    },
    # Transaction pooler (port 6543) - aws-1
    {
        "name": "Transaction Pooler (aws-1, port 6543)",
        "url": f"postgresql://postgres.{PROJECT_REF}:{PASSWORD}@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres"
    },
    # Session pooler (port 5432) - aws-0
    {
        "name": "Session Pooler (aws-0, port 5432)",
        "url": f"postgresql://postgres.{PROJECT_REF}:{PASSWORD}@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres"
    },
    # Direct connection (port 5432) - db host
    {
        "name": "Direct Connection (port 5432)",
        "url": f"postgresql://postgres:{PASSWORD}@db.{PROJECT_REF}.supabase.co:5432/postgres"
    },
    # Session pooler (port 6543) - alternate
    {
        "name": "Session Pooler (aws-0, port 6543)",
        "url": f"postgresql://postgres:{PASSWORD}@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"
    },
]

print(f"\nProject Reference: {PROJECT_REF}")
print(f"Testing {len(connection_strings)} connection formats...\n")

successful_connections = []

for i, config in enumerate(connection_strings, 1):
    print(f"\n[{i}/{len(connection_strings)}] Testing: {config['name']}")
    print(f"URL: {config['url'][:80]}...")
    
    try:
        conn = psycopg2.connect(config['url'])
        cur = conn.cursor()
        
        # Test query
        cur.execute("SELECT current_database(), current_user, version()")
        result = cur.fetchone()
        
        print(f"✓ SUCCESS!")
        print(f"  Database: {result[0]}")
        print(f"  User: {result[1]}")
        print(f"  PostgreSQL: {result[2][:50]}...")
        
        # Test if tables exist
        cur.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name
        """)
        tables = cur.fetchall()
        
        if tables:
            print(f"  Tables found: {len(tables)}")
            for table in tables[:5]:
                print(f"    - {table[0]}")
            if len(tables) > 5:
                print(f"    ... and {len(tables) - 5} more")
        else:
            print(f"  No tables found (might need to run schema)")
        
        cur.close()
        conn.close()
        
        successful_connections.append(config)
        
    except psycopg2.OperationalError as e:
        print(f"✗ FAILED: {str(e)[:100]}...")
    except Exception as e:
        print(f"✗ ERROR: {str(e)[:100]}...")

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

if successful_connections:
    print(f"\n✓ Found {len(successful_connections)} working connection(s):\n")
    
    for config in successful_connections:
        print(f"✓ {config['name']}")
        print(f"  {config['url']}\n")
    
    print("=" * 70)
    print("RECOMMENDED .ENV CONFIGURATION:")
    print("=" * 70)
    print(f"\nDATABASE_URL={successful_connections[0]['url']}\n")
    
    # Save to .env.working
    with open('.env.working', 'w') as f:
        f.write(f"# Working connection string - tested at {os.popen('date').read().strip()}\n")
        f.write(f"DATABASE_URL={successful_connections[0]['url']}\n")
    
    print("✓ Saved to .env.working")
    print("\nCopy connection string di atas ke file .env Anda!")
    
else:
    print("\n✗ No working connections found!")
    print("\nTroubleshooting:")
    print("1. Cek password di Supabase Dashboard → Settings → Database")
    print("2. Reset password jika perlu")
    print("3. Pastikan project reference benar: " + PROJECT_REF)
    print("4. Coba copy full connection string dari dashboard")

print("=" * 70)
