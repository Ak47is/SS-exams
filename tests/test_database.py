"""
Unit tests for database operations
Tests basic CRUD operations and connection handling
"""

import pytest
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text
from config import ClientConfig
from .test_helper import setup_test_sqlite, setup_test_postgresql

def test_sqlite_connection(db_connection):
    """Test SQLite database connection"""
    # Setup SQLite database
    db_file = setup_test_sqlite()
    
    # Connect using the test database file
    assert db_connection.connect_sqlite(db_file)
    assert db_connection.check_connection()
    assert not ClientConfig.NETWORK_MODE
    
    # Test basic query
    with db_connection.engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        assert result == 1

def test_postgresql_connection(db_connection):
    """Test PostgreSQL database connection"""
    # Setup PostgreSQL test database
    db_url = setup_test_postgresql()
    
    # Connect using the test database URL
    assert db_connection.connect_postgresql(db_url, pool_size=2)
    assert db_connection.check_connection()
    assert ClientConfig.NETWORK_MODE
    
    # Test basic query
    with db_connection.engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        assert result == 1

def test_connection_retry(db_connection):
    """Test connection retry mechanism"""
    # Force disconnect
    if hasattr(db_connection, 'engine'):
        db_connection.engine.dispose()
    
    # Attempt reconnect
    if ClientConfig.NETWORK_MODE:
        status = db_connection.connect_postgresql(
            ClientConfig.DATABASE_URL,
            pool_size=2,
            max_retries=3
        )
    else:
        status = db_connection.connect_sqlite(ClientConfig.DATABASE_FILE)
    
    assert status
    assert db_connection.check_connection()

def test_connection_pool(db_connection):
    """Test connection pooling"""
    if not ClientConfig.NETWORK_MODE:
        pytest.skip("Pooling only available in network mode")
    
    # Get multiple connections from pool
    connections = []
    try:
        for _ in range(3):
            conn = db_connection.engine.connect()
            connections.append(conn)
            
        # Verify all connections work
        for conn in connections:
            result = conn.execute(text("SELECT 1")).scalar()
            assert result == 1
            
    finally:
        # Close all connections
        for conn in connections:
            if not conn.closed:
                conn.close()

def test_invalid_connection():
    """Test handling of invalid connection attempts"""
    from database_factory import DatabaseFactory
    
    db = DatabaseFactory()
    
    # Test invalid SQLite
    assert not db.connect_sqlite("nonexistent/path/db.sqlite")
    
    # Test invalid PostgreSQL
    assert not db.connect_postgresql(
        "postgresql://invalid:invalid@localhost:5432/invalid",
        pool_size=1,
        max_retries=1
    )

def test_query_execution(db_connection):
    """Test query execution and error handling"""
    # Test valid query
    try:
        with db_connection.engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()
            assert result == 1
    except SQLAlchemyError:
        pytest.fail("Valid query execution failed")
    
    # Test invalid query
    with pytest.raises(SQLAlchemyError):
        with db_connection.engine.connect() as conn:
            conn.execute(text("SELECT * FROM nonexistent_table"))