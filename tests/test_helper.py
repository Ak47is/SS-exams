"""
Test helper functions for IELTS Platform tests
"""

import os
import tempfile
from pathlib import Path
from config import ClientConfig
from database_factory import db

def setup_test_sqlite():
    """Setup SQLite test database"""
    # Create temporary database file
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    temp_db.close()
    
    # Configure test settings
    ClientConfig.NETWORK_MODE = False
    ClientConfig.DATABASE_FILE = temp_db.name
    
    # Initialize SQLite database
    db.connect_sqlite(temp_db.name)
    
    with db.engine.connect() as conn:
        # Create test tables
        from sqlalchemy import text
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS students (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        """))
        
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS exams (
                exam_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                exam_type TEXT NOT NULL
            )
        """))
    
    return temp_db.name

def setup_test_postgresql():
    """Setup PostgreSQL test database"""
    test_db = {
        'host': os.getenv('TEST_DB_HOST', 'localhost'),
        'port': os.getenv('TEST_DB_PORT', '5432'),
        'database': os.getenv('TEST_DB_NAME', 'ielts_test'),
        'user': os.getenv('TEST_DB_USER', 'postgres'),
        'password': os.getenv('TEST_DB_PASSWORD', '12344123')
    }
    
    # Create database URL with SSL disabled
    db_url = (f"postgresql://{test_db['user']}:{test_db['password']}"
              f"@{test_db['host']}:{test_db['port']}/{test_db['database']}?sslmode=disable")
    
    # Configure test settings
    ClientConfig.NETWORK_MODE = True
    ClientConfig.DB_HOST = test_db['host']
    ClientConfig.DB_PORT = test_db['port']
    ClientConfig.DB_NAME = test_db['database']
    ClientConfig.DB_USER = test_db['user']
    ClientConfig.DB_PASSWORD = test_db['password']
    ClientConfig.DATABASE_URL = db_url
    
    return db_url