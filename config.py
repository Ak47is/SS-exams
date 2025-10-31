"""
Configuration management for IELTS Platform
Supports both local SQLite and network PostgreSQL modes
"""

import os
import json
from pathlib import Path

class ClientConfig:
    """Client application configuration"""
    
    # Network mode flag
    NETWORK_MODE = False
    
    # Database settings
    DB_HOST = "localhost"
    DB_PORT = "5432"
    DB_NAME = "ielts_platform"
    DB_USER = "ielts_user"
    DB_PASSWORD = ""
    
    # SQLite settings
    DATABASE_FILE = "ielts_platform.db"
    
    # Connection pool settings
    POOL_SIZE = 20  # Optimal for concurrent users
    MAX_OVERFLOW = 40  # Allow burst capacity
    POOL_TIMEOUT = 30  # Connection timeout (seconds)
    POOL_RECYCLE = 1800  # Recycle connections every 30 minutes
    MAX_RETRIES = 3
    
    # Redis cache settings
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    REDIS_DB = 0
    REDIS_TIMEOUT = 300  # Cache timeout in seconds
    
    @classmethod
    def initialize(cls):
        """Initialize configuration"""
        # Load from config file if exists
        config_file = Path.home() / ".ielts_platform" / "config.json"
        if config_file.exists():
            try:
                with open(config_file) as f:
                    config = json.load(f)
                    
                # Update configuration
                for key, value in config.items():
                    if hasattr(cls, key):
                        setattr(cls, key, value)
            except:
                pass  # Use defaults if config load fails
        
        # Create PostgreSQL URL if in network mode
        if cls.NETWORK_MODE:
            cls.DATABASE_URL = (
                f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}"
                f"@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
            )
    
    @classmethod
    def save(cls):
        """Save configuration to file"""
        config = {
            "NETWORK_MODE": cls.NETWORK_MODE,
            "DB_HOST": cls.DB_HOST,
            "DB_PORT": cls.DB_PORT,
            "DB_NAME": cls.DB_NAME,
            "DB_USER": cls.DB_USER,
            "DB_PASSWORD": cls.DB_PASSWORD,
            "DATABASE_FILE": cls.DATABASE_FILE,
            "POOL_SIZE": cls.POOL_SIZE,
            "MAX_RETRIES": cls.MAX_RETRIES
        }
        
        # Ensure config directory exists
        config_dir = Path.home() / ".ielts_platform"
        config_dir.mkdir(exist_ok=True)
        
        # Save configuration
        config_file = config_dir / "config.json"
        with open(config_file, "w") as f:
            json.dump(config, f, indent=4)