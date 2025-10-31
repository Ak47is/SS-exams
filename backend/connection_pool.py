"""
Database connection pool manager for PostgreSQL connections
"""

import logging
import time
from typing import Any, Optional
from contextlib import contextmanager
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.exc import DBAPIError, SQLAlchemyError
from sqlalchemy.pool import QueuePool

from config import ConfigurationManager as config

logger = logging.getLogger(__name__)

class ConnectionPool:
    """Manages database connection pooling"""
    
    def __init__(self):
        """Initialize connection pool"""
        self.engine = self._create_engine()
        self.session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(self.session_factory)
        
        # Set up engine event listeners
        self._setup_engine_events()
    
    def _create_engine(self):
        """Create SQLAlchemy engine with connection pooling"""
        return create_engine(
            config.get_database_url(),
            poolclass=QueuePool,
            pool_size=config.POOL_CONFIG['POOL_SIZE'],
            max_overflow=config.POOL_CONFIG['MAX_OVERFLOW'],
            pool_timeout=config.POOL_CONFIG['POOL_TIMEOUT'],
            pool_recycle=config.POOL_CONFIG['POOL_RECYCLE'],
            echo=False  # Set to True for SQL query logging
        )
    
    def _setup_engine_events(self):
        """Set up event listeners for the engine"""
        
        @event.listens_for(self.engine, 'checkout')
        def receive_checkout(dbapi_conn, connection_record, connection_proxy):
            """Called when a connection is checked out from the pool"""
            logger.debug("Connection checked out from pool")
        
        @event.listens_for(self.engine, 'checkin')
        def receive_checkin(dbapi_conn, connection_record):
            """Called when a connection is checked back into the pool"""
            logger.debug("Connection returned to pool")
        
        @event.listens_for(self.engine, 'connect')
        def receive_connect(dbapi_conn, connection_record):
            """Called when a new connection is created"""
            logger.info("New database connection created")
    
    @contextmanager
    def get_connection(self, retries: int = 3, retry_delay: float = 0.5):
        """
        Get a database connection from the pool with retry logic
        
        Args:
            retries: Number of times to retry getting a connection
            retry_delay: Delay in seconds between retries
        """
        attempt = 0
        last_error = None
        
        while attempt < retries:
            try:
                session = self.Session()
                try:
                    yield session
                    session.commit()
                    break
                except Exception as e:
                    session.rollback()
                    raise
                finally:
                    session.close()
                    
            except (DBAPIError, SQLAlchemyError) as e:
                last_error = e
                attempt += 1
                if attempt < retries:
                    logger.warning(f"Database connection attempt {attempt} failed: {e}")
                    time.sleep(retry_delay)
                continue
                
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                raise
        
        if attempt == retries:
            logger.error(f"Failed to get database connection after {retries} attempts")
            raise last_error
    
    def execute(self, query: str, params: tuple = (), retries: int = 3) -> Any:
        """
        Execute a database query using a connection from the pool
        
        Args:
            query: SQL query to execute
            params: Query parameters
            retries: Number of times to retry on failure
        """
        with self.get_connection(retries=retries) as session:
            return session.execute(query, params)
    
    def health_check(self) -> bool:
        """
        Check if the connection pool is healthy
        Returns True if a test query succeeds, False otherwise
        """
        try:
            with self.get_connection() as session:
                session.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    def get_pool_status(self) -> dict:
        """Get current status of the connection pool"""
        return {
            'size': self.engine.pool.size(),
            'checkedin': self.engine.pool.checkedin(),
            'checkedout': self.engine.pool.checkedout(),
            'overflow': self.engine.pool.overflow()
        }
    
    def dispose(self):
        """Dispose of the connection pool"""
        self.engine.dispose()
        logger.info("Connection pool disposed")

# Create global connection pool instance
pool = ConnectionPool()

# Export pool instance
__all__ = ['pool']