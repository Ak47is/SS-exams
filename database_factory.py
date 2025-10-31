"""
Database factory for IELTS Platform
Manages PostgreSQL database connections with connection pooling
"""

from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool
from sqlalchemy.exc import SQLAlchemyError
import logging
from typing import Dict, Optional, Any

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatabaseFactory:
    """Factory for creating and managing database connections"""
    
    def __init__(self):
        self.engine = None
    
    def connect_postgresql(self, url: str, pool_size: int = 20, pool_timeout: int = 30) -> bool:
        """Connect to PostgreSQL database with connection pooling"""
        try:
            self.engine = create_engine(
                url,
                poolclass=QueuePool,
                pool_size=pool_size,
                pool_timeout=pool_timeout,
                connect_args={
                    'sslmode': 'disable',  # Disable SSL for local testing
                    'keepalives': 1,
                    'keepalives_idle': 30,
                    'keepalives_interval': 10,
                    'keepalives_count': 5
                }
            )
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                logger.info("Successfully connected to PostgreSQL")
                return True
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to connect to PostgreSQL: {str(e)}")
            return False
    
    def check_connection(self) -> bool:
        """Check if database connection is alive"""
        if not self.engine:
            return False
            
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
            
        except Exception as e:
            logger.error(f"Connection check failed: {str(e)}")
            return False
    
    def execute(self, query: str, params: Optional[Dict] = None) -> Any:
        """Execute a database query"""
        if not self.engine:
            raise RuntimeError("Database not connected")
            
        try:
            with self.engine.connect() as conn:
                try:
                    if params is None:
                        return conn.execute(text(query))
                    
                    query_obj = text(query)
                    return conn.execute(query_obj, params)
                    
                except Exception as e:
                    logger.error(f"Error executing query: {str(e)}")
                    logger.error(f"Query: {query}")
                    logger.error(f"Parameters: {params}")
                    raise e
                    
        except SQLAlchemyError as e:
            raise RuntimeError(f"Query execution failed: {str(e)}")
            
# Global database instance
db = DatabaseFactory()