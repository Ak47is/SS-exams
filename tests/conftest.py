"""
Test configuration and fixtures for IELTS Platform
"""

import os
import pytest
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from config import ClientConfig
from database_factory import db

@pytest.fixture(scope="session")
def test_config():
    """Configure test environment"""
    # Create temporary SQLite database
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    temp_db.close()
    
    # Configure test settings
    ClientConfig.NETWORK_MODE = False
    ClientConfig.DATABASE_FILE = temp_db.name
    
    yield ClientConfig

    # Cleanup
    from database_factory import db
    if hasattr(db, 'engine') and db.engine:
        db.engine.dispose()
    try:
        os.unlink(temp_db.name)
    except PermissionError:
        pass  # Ignore cleanup errors in Windows@pytest.fixture(scope="session")
def test_postgresql():
    """Configure test PostgreSQL database"""
    # Test database configuration
    test_db = {
        'host': os.getenv('TEST_DB_HOST', 'localhost'),
        'port': os.getenv('TEST_DB_PORT', '5432'),
        'database': os.getenv('TEST_DB_NAME', 'ielts_test'),
        'user': os.getenv('TEST_DB_USER', 'ielts_test'),
        'password': os.getenv('TEST_DB_PASSWORD', 'test_password')
    }
    
    # Create test database URL
    db_url = (f"postgresql://{test_db['user']}:{test_db['password']}"
             f"@{test_db['host']}:{test_db['port']}/{test_db['database']}")
    
    # Configure network mode
    ClientConfig.NETWORK_MODE = True
    ClientConfig.DB_HOST = test_db['host']
    ClientConfig.DB_PORT = test_db['port']
    ClientConfig.DB_NAME = test_db['database']
    ClientConfig.DB_USER = test_db['user']
    ClientConfig.DB_PASSWORD = test_db['password']
    ClientConfig.DATABASE_URL = db_url
    
    yield ClientConfig

@pytest.fixture
def db_connection(test_config):
    """Provide a database connection for tests"""
    # Connect to test database
    if test_config.NETWORK_MODE:
        db.connect_postgresql(
            test_config.DATABASE_URL,
            pool_size=2,
            max_retries=1
        )
    else:
        db.connect_sqlite(test_config.DATABASE_FILE)
    
    yield db
    
    # Cleanup database
    if hasattr(db, 'engine'):
        db.engine.dispose()

@pytest.fixture
def sample_data():
    """Provide sample test data"""
    return {
        'users': [
            {'id': 1, 'username': 'test_admin', 'role': 'admin'},
            {'id': 2, 'username': 'test_teacher', 'role': 'teacher'},
            {'id': 3, 'username': 'test_student', 'role': 'student'}
        ],
        'tests': [
            {'id': 1, 'name': 'IELTS General Test 1', 'type': 'general'},
            {'id': 2, 'name': 'IELTS Academic Test 1', 'type': 'academic'}
        ]
    }