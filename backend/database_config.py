"""
Database configuration module for IELTS Platform
Handles both SQLite and PostgreSQL configurations
"""

import os
import sys
from pathlib import Path
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration for both SQLite and PostgreSQL"""
    
    # Environment detection
    NETWORK_MODE = os.environ.get('NETWORK_MODE', 'false').lower() == 'true'
    
    # Base paths
    if getattr(sys, 'frozen', False):
        # Running as compiled EXE
        BASE_DIR = Path(os.getcwd())
    else:
        # Running as script
        BASE_DIR = Path(__file__).parent.parent
    
    DATA_DIR = BASE_DIR / 'data'
    
    # Ensure data directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # PostgreSQL Configuration
    POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = int(os.environ.get('POSTGRES_PORT', '5432'))
    POSTGRES_DB = os.environ.get('POSTGRES_DB', 'ielts_db')
    POSTGRES_USER = os.environ.get('POSTGRES_USER', 'ielts_user')
    POSTGRES_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'ielts_password_123')
    
    # SQLite Configuration
    SQLITE_DB = DATA_DIR / 'ielts.db'
    
    # Connection pool settings
    POOL_SIZE = int(os.environ.get('DB_POOL_SIZE', '20'))
    MAX_OVERFLOW = int(os.environ.get('DB_MAX_OVERFLOW', '40'))
    POOL_TIMEOUT = int(os.environ.get('DB_POOL_TIMEOUT', '30'))
    POOL_RECYCLE = int(os.environ.get('DB_POOL_RECYCLE', '3600'))
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get the appropriate database URL based on mode"""
        if cls.NETWORK_MODE:
            return f"postgresql://{cls.POSTGRES_USER}:{cls.POSTGRES_PASSWORD}@{cls.POSTGRES_HOST}:{cls.POSTGRES_PORT}/{cls.POSTGRES_DB}"
        return f"sqlite:///{cls.SQLITE_DB}"
    
    @classmethod
    def get_connection_args(cls) -> dict:
        """Get database-specific connection arguments"""
        if cls.NETWORK_MODE:
            return {
                'pool_size': cls.POOL_SIZE,
                'max_overflow': cls.MAX_OVERFLOW,
                'pool_timeout': cls.POOL_TIMEOUT,
                'pool_recycle': cls.POOL_RECYCLE,
            }
        return {
            'check_same_thread': False  # Required for SQLite
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate the current configuration"""
        try:
            if cls.NETWORK_MODE:
                # Check PostgreSQL configuration
                if not all([cls.POSTGRES_HOST, cls.POSTGRES_PORT, 
                          cls.POSTGRES_DB, cls.POSTGRES_USER, 
                          cls.POSTGRES_PASSWORD]):
                    logger.error("Missing PostgreSQL configuration")
                    return False
                    
                # Validate pool settings
                if not all([isinstance(cls.POOL_SIZE, int), 
                          isinstance(cls.MAX_OVERFLOW, int),
                          isinstance(cls.POOL_TIMEOUT, int),
                          isinstance(cls.POOL_RECYCLE, int)]):
                    logger.error("Invalid pool configuration")
                    return False
            else:
                # Check SQLite configuration
                if not cls.DATA_DIR.exists():
                    logger.error(f"Data directory not found: {cls.DATA_DIR}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            return False
    
    @classmethod
    def get_config_summary(cls) -> dict:
        """Get a summary of the current configuration"""
        return {
            'mode': 'postgresql' if cls.NETWORK_MODE else 'sqlite',
            'database_url': cls.get_database_url(),
            'connection_args': cls.get_connection_args(),
            'data_dir': str(cls.DATA_DIR),
            'network_mode': cls.NETWORK_MODE
        }