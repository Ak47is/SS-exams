"""
Database factory module - handles switching between SQLite and PostgreSQL
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

from database_config import DatabaseConfig

logger = logging.getLogger(__name__)

class DatabaseInterface(ABC):
    """Abstract base class for database implementations"""
    
    @abstractmethod
    def get_connection(self):
        """Get database connection"""
        pass
    
    @abstractmethod
    def execute(self, query: str, params: tuple = ()) -> Any:
        """Execute a database query"""
        pass
    
    @abstractmethod
    def commit(self):
        """Commit current transaction"""
        pass
    
    @abstractmethod
    def rollback(self):
        """Rollback current transaction"""
        pass
    
    @abstractmethod
    def close(self):
        """Close database connection"""
        pass

class PostgreSQLDatabase(DatabaseInterface):
    """PostgreSQL database implementation"""
    
    def __init__(self):
        """Initialize PostgreSQL database connection"""
        self.engine = create_engine(
            DatabaseConfig.get_database_url(),
            **DatabaseConfig.get_connection_args()
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        self._test_connection()
    
    def _test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                conn.execute("SELECT 1")
            logger.info("✓ PostgreSQL connection successful")
        except Exception as e:
            logger.error(f"✗ PostgreSQL connection failed: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get database connection from pool"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    
    def execute(self, query: str, params: tuple = ()) -> Any:
        """Execute a database query"""
        with self.get_connection() as conn:
            return conn.execute(query, params)
    
    def commit(self):
        """Commit is handled by context manager"""
        pass
    
    def rollback(self):
        """Rollback is handled by context manager"""
        pass
    
    def close(self):
        """Close all connections in pool"""
        self.engine.dispose()

class SQLiteDatabase(DatabaseInterface):
    """SQLite database implementation"""
    
    def __init__(self):
        """Initialize SQLite database"""
        import sqlite3
        self.db_path = str(DatabaseConfig.SQLITE_DB)
        self._conn = None
        self._test_connection()
    
    def _test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                conn.execute("SELECT 1")
            logger.info("✓ SQLite connection successful")
        except Exception as e:
            logger.error(f"✗ SQLite connection failed: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get SQLite connection"""
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def execute(self, query: str, params: tuple = ()) -> Any:
        """Execute a database query"""
        with self.get_connection() as conn:
            return conn.execute(query, params)
    
    def commit(self):
        """Commit is handled by context manager"""
        pass
    
    def rollback(self):
        """Rollback is handled by context manager"""
        pass
    
    def close(self):
        """Close connection if open"""
        if self._conn:
            self._conn.close()
            self._conn = None

class DatabaseFactory:
    """Factory class to create appropriate database instance"""
    
    @staticmethod
    def create_database() -> DatabaseInterface:
        """Create and return appropriate database instance"""
        if DatabaseConfig.NETWORK_MODE:
            logger.info("Creating PostgreSQL database instance")
            return PostgreSQLDatabase()
        else:
            logger.info("Creating SQLite database instance")
            return SQLiteDatabase()

# Create global database instance
try:
    db = DatabaseFactory.create_database()
    logger.info(f"✓ Database initialized in {'NETWORK' if DatabaseConfig.NETWORK_MODE else 'LOCAL'} mode")
except Exception as e:
    logger.error(f"✗ Failed to initialize database: {e}")
    raise

# Export database instance
__all__ = ['db', 'DatabaseFactory', 'DatabaseInterface']

