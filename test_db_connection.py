"""
Test PostgreSQL database connection with OpenSSL 3.x settings
"""
import psycopg2
from sqlalchemy import create_engine
import os

def test_psycopg2_connection():
    """Test direct connection using psycopg2"""
    print("\n=== Testing psycopg2 connection ===")
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            user='ielts_user',
            password='ielts_password_123',
            database='ielts_db',
            sslmode='prefer',
            ssl_min_protocol_version='TLSv1.2'
        )
        
        # Test the connection
        cur = conn.cursor()
        cur.execute('SELECT version()')
        version = cur.fetchone()
        print("✓ Connection successful!")
        print(f"✓ Server version: {version[0]}")
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"✕ Connection failed: {str(e)}")
        return False

def test_sqlalchemy_connection():
    """Test connection using SQLAlchemy"""
    print("\n=== Testing SQLAlchemy connection ===")
    try:
        engine = create_engine(
            "postgresql://ielts_user:ielts_password_123@localhost:5432/ielts_db",
            connect_args={
                'sslmode': 'prefer',
                'ssl_min_protocol_version': 'TLSv1.2'
            }
        )
        
        # Test the connection
        from sqlalchemy import text
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.scalar()
            print("✓ Connection successful!")
            print(f"✓ Server version: {version}")
            
        return True
    except Exception as e:
        print(f"✕ Connection failed: {str(e)}")
        return False

def main():
    """Run all connection tests"""
    print("PostgreSQL Connection Test")
    print("=========================")
    
    # First verify PATH is set correctly
    pg_path = os.environ.get('PATH', '').lower()
    if 'postgresql' not in pg_path:
        print("\n⚠ WARNING: PostgreSQL bin directory not found in PATH")
        print("Running: check_postgresql_openssl3.py to fix PATH...")
        import check_postgresql_openssl3
        check_postgresql_openssl3.main()
        print("\nPlease restart the terminal and run this script again.")
        return False
    
    # Run connection tests
    psycopg2_ok = test_psycopg2_connection()
    sqlalchemy_ok = test_sqlalchemy_connection()
    
    print("\n=== Test Summary ===")
    print(f"psycopg2 connection: {'✓ Success' if psycopg2_ok else '✕ Failed'}")
    print(f"SQLAlchemy connection: {'✓ Success' if sqlalchemy_ok else '✕ Failed'}")
    
    return psycopg2_ok and sqlalchemy_ok

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
